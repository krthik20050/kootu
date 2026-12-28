"""Read-only COK road and flight information. Neither endpoint creates a booking."""

import logging
import os
import time
from collections import deque
from datetime import UTC, date, datetime
from threading import Lock
from typing import Literal

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request, Response
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, ValidationError

from app.airport_catalog import POINTS, Destination, Terminal
from app.core.auth import passenger
from app.core.config import Settings
from app.core.rate_limit import provider_budget
from app.services.geoapify import GeoapifyRouting
from app.services.providers import flight_status

router = APIRouter(prefix="/airport", tags=["airport"])


def airport_settings(request: Request, _: None = Depends(provider_budget)) -> Settings:
    return request.app.state.settings


def install_demo_airport(app: FastAPI) -> None:
    """Use a small per-process quota, separate from production auth and PostgreSQL."""
    enabled = os.environ.get("KOOTU_DEMO_PROVIDERS") == "true"
    config = Settings() if enabled else None
    if enabled:
        # Avoid logging full provider URLs, which may contain API keys.
        logging.getLogger("httpx2").setLevel(logging.WARNING)
        logging.getLogger("httpcore").setLevel(logging.WARNING)
    budget: deque[float] = deque()
    lock = Lock()

    def demo_settings(_=Depends(passenger)) -> Settings:
        if config is None:
            raise HTTPException(503, "Live lookups are off in this demo.")
        now = time.monotonic()
        with lock:
            while budget and now - budget[0] >= 3600:
                budget.popleft()
            if len(budget) >= 30:
                raise HTTPException(429, "Demo lookup limit reached. Try again later.")
            budget.append(now)
        return config

    app.dependency_overrides[airport_settings] = demo_settings
    app.include_router(router)


class RoadQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")
    terminal: Terminal
    destination: Destination


class RoadPreview(BaseModel):
    distance_metres: float = Field(gt=0, allow_inf_nan=False)
    duration_seconds: float = Field(gt=0, allow_inf_nan=False)
    # Always [latitude, longitude] in this API, unlike GeoJSON.
    path: list[list[float]] = Field(min_length=2, max_length=15000)


@router.post("/route", response_model=RoadPreview)
def preview(body: RoadQuery, settings: Settings = Depends(airport_settings)) -> RoadPreview:
    start, end = POINTS[body.terminal], POINTS[body.destination]
    # Request GeoJSON through the existing server-side, cached Geoapify adapter.
    # Do not combine Google Routes content with another company's basemap.
    data = GeoapifyRouting(settings)._get(
        "routing",
        {
            "waypoints": f"{start[0]},{start[1]}|{end[0]},{end[1]}",
            "mode": "drive",
            "units": "metric",
            "format": "geojson",
        },
    )
    try:
        feature = data["features"][0]
        geometry = feature["geometry"]
        if geometry["type"] != "MultiLineString" or len(geometry["coordinates"]) != 1:
            raise ValueError
        line = geometry["coordinates"][0]
        if not isinstance(line, list) or not 2 <= len(line) <= 15000:
            raise ValueError
        path = []
        for lng, lat in line:
            if not (8.2 < lat < 11 and 75 < lng < 77.5):
                raise ValueError
            path.append([lat, lng])
        for point, anchor in ((path[0], start), (path[-1], end)):
            if max(abs(point[k] - anchor[k]) for k in [0, 1]) > 0.015:
                raise ValueError
        return RoadPreview(
            distance_metres=feature["properties"]["distance"],
            duration_seconds=feature["properties"]["time"],
            path=path,
        )
    except (KeyError, IndexError, TypeError, ValueError):
        raise HTTPException(502, "No reliable driving route is available.") from None


class FlightQuery(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    number: str = Field(pattern=r"^[A-Z0-9]{2,3}[0-9]{1,4}$")
    flight_date: date


class FlightPreview(BaseModel):
    number: str
    status: Literal["scheduled", "active", "landed", "cancelled", "incident", "diverted", "unknown"]
    origin: str | None
    terminal: Terminal | None
    scheduled: AwareDatetime | None
    estimated: AwareDatetime | None
    actual: AwareDatetime | None
    checked_at: AwareDatetime


def timestamp(value: object) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else None


@router.post("/flight", response_model=FlightPreview)
def arrival(
    body: FlightQuery, response: Response, settings: Settings = Depends(airport_settings)
) -> FlightPreview:
    response.headers["Cache-Control"] = "private, no-store"
    row = flight_status(settings, body.number, body.flight_date, "COK")
    if not row:
        raise HTTPException(404, "No matching COK arrival in the current feed. Check the board.")
    arrival_data = row["arrival"]
    terminal = str(arrival_data.get("terminal", "")).upper().strip()
    terminals: dict[str, Terminal] = {"1": "COK T1", "T1": "COK T1", "3": "COK T3", "T3": "COK T3"}
    status = row.get("flight_status") or "unknown"
    if status in ("cancelled", "incident", "diverted"):
        terminal = ""
    departure = row.get("departure")
    origin = departure.get("iata") if isinstance(departure, dict) else None
    if not (isinstance(origin, str) and len(origin) == 3 and origin.isalpha()):
        origin = None
    try:
        result = FlightPreview(
            number=body.number,
            status=status,
            origin=origin,
            terminal=terminals.get(terminal),
            scheduled=timestamp(arrival_data.get("scheduled")),
            estimated=timestamp(arrival_data.get("estimated")),
            actual=timestamp(arrival_data.get("actual")),
            checked_at=datetime.now(UTC),
        )
    except ValidationError:
        raise HTTPException(502, "Unable to verify this flight status.") from None
    if status not in ("cancelled", "incident", "diverted") and not any(
        (result.scheduled, result.estimated, result.actual)
    ):
        raise HTTPException(502, "The flight feed has no reliable arrival time.")
    return result
