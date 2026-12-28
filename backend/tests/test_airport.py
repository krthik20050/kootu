"""COK integration contracts use synthetic provider responses, never live keys."""

import json
from pathlib import Path
from typing import get_args
from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.airport_catalog import POINTS, Destination, Terminal
from app.api import airport
from app.core.config import Settings
from app.core.rate_limit import provider_budget
from app.main import create_app
from pool_demo import sandbox

flight = {"number": "6E123", "flight_date": "2026-12-28"}
route = {"terminal": "COK T1", "destination": "Aluva Metro"}


@pytest.fixture
def airport_api():
    app = FastAPI()
    app.include_router(airport.router)
    app.state.settings = Settings(
        app_env="test", _env_file=None, geoapify_api_key=None, aviationstack_api_key=None
    )
    app.dependency_overrides[provider_budget] = lambda: None
    with TestClient(app) as client:
        yield client


def test_catalog_matches_client():
    web = Path(__file__).resolve().parents[2] / "frontend/src/components/airport-map/points.json"
    assert json.loads(web.read_text(encoding="utf8")) == {k: list(v) for k, v in POINTS.items()}
    assert set(POINTS) == set(get_args(Destination)) | set(get_args(Terminal))
    assert len(set(POINTS.values())) == len(POINTS)
    assert all(8.2 < lat < 11 and 75 < lng < 77.5 for lat, lng in POINTS.values())


def test_live_requires_identity():
    app = create_app(Settings(app_env="test", _env_file=None))
    with TestClient(app) as client:
        for endpoint, body in (("flight", flight), ("route", route)):
            assert client.post(f"/airport/{endpoint}", json=body).status_code == 401


def test_missing_keys_and_unsupported_stops(airport_api):
    for endpoint, body in (("flight", flight), ("route", route)):
        assert airport_api.post(f"/airport/{endpoint}", json=body).status_code == 503
    for invalid in ({"terminal": "COK T2"}, {"destination": "My address"}, {"lat": 12}):
        assert airport_api.post("/airport/route", json=route | invalid).status_code == 422


def test_demo_requires_opt_in(tmp_path, monkeypatch):
    monkeypatch.delenv("KOOTU_DEMO_PROVIDERS", raising=False)
    app = sandbox(tmp_path / "demo.sqlite")
    with TestClient(app, headers={"Authorization": f"Bearer {uuid4()}"}) as client:
        r = client.post("/airport/route", json=route)
        assert r.status_code == 503 and "off" in r.json()["detail"]
    app.state.engine.dispose()


def test_demo_quota_shared_across_guests(tmp_path, monkeypatch):
    monkeypatch.setenv("KOOTU_DEMO_PROVIDERS", "true")
    monkeypatch.setattr(
        airport, "Settings", lambda: Settings(_env_file=None, aviationstack_api_key=None)
    )
    monkeypatch.setattr(airport, "flight_status", lambda *_: None)
    app = sandbox(tmp_path / "demo.sqlite")
    with TestClient(app) as client:
        for i in range(31):
            r = client.post(
                "/airport/flight", json=flight, headers={"Authorization": f"Bearer {uuid4()}"}
            )
            assert r.status_code == (404 if i < 30 else 429)
    app.state.engine.dispose()


def test_road_preview(airport_api, monkeypatch):
    origin = list(POINTS["COK T1"])
    end = list(POINTS["Aluva Metro"])
    line = [origin[::-1], end[::-1]]

    def fetch(_, endpoint, params):
        assert endpoint == "routing" and params["format"] == "geojson"
        assert params["waypoints"] == "10.15508,76.38979|10.1101,76.34952"
        return {
            "features": [
                {
                    "properties": {"time": 900, "distance": 11800},
                    "geometry": {"type": "MultiLineString", "coordinates": [line]},
                }
            ]
        }

    monkeypatch.setattr(airport.GeoapifyRouting, "_get", fetch)
    r = airport_api.post("/airport/route", json=route)
    assert r.json() == {"duration_seconds": 900, "distance_metres": 11800, "path": [origin, end]}
    for bad in ([10, 76], [76.8, 10.7], ["x", None], [76, 10, 37]):
        line[-1] = bad
        assert airport_api.post("/airport/route", json=route).status_code == 502


def test_overnight_arrival_and_disruption(airport_api, monkeypatch):
    row = {
        "departure": {"iata": "DEL"},
        "flight_status": "active",
        "arrival": {
            "scheduled": "2026-12-29T00:02:00+05:30",
            "estimated": "2026-12-29T00:30:00+05:30",
            "terminal": "3",
            "actual": None,
        },
        "private": "never expose this",
    }

    def fetch(_, number, date, airport_code):
        assert (number, date.isoformat(), airport_code) == ("6E123", "2026-12-28", "COK")
        return row

    monkeypatch.setattr(airport, "flight_status", fetch)
    response = airport_api.post("/airport/flight", json=flight)
    assert response.headers["cache-control"] == "private, no-store"
    assert "private" not in response.json()
    result = response.json()
    assert result["scheduled"] != result["estimated"] and result["terminal"] == "COK T3"
    assert result["origin"] == "DEL" and result["actual"] is None
    row["flight_status"] = "diverted"
    assert airport_api.post("/airport/flight", json=flight).json()["terminal"] is None
    row["flight_status"] = "landed"
    row["arrival"] = {"scheduled": "2026-12-29T00:02:00"}
    assert airport_api.post("/airport/flight", json=flight).status_code == 502
    row.clear()
    assert airport_api.post("/airport/flight", json=flight).status_code == 404
