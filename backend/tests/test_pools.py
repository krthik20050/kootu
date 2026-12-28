import os
import secrets
import socket
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from uuid import uuid4

import pytest
from fastapi import Request
from fastapi.testclient import TestClient
from sqlalchemy.engine import URL

from app.api import pools
from app.core.auth import Identity, verify_token
from app.core.config import Settings
from app.main import create_app
from pool_demo import sandbox

trip = dict(terminal="COK T1", destination="Aluva Metro", seats=1, bags=1)


@pytest.fixture
def api(tmp_path):
    app = sandbox(tmp_path / "pool.db")
    with TestClient(app) as client:
        yield client
    app.state.engine.dispose()


def party():
    return {"Authorization": f"Bearer {uuid4()}"}


def test_simulated_party_stays_out_of_shared_queue(api):
    rider = party()
    route = {**trip, "destination": "Thiruvananthapuram Central", "seats": 3, "bags": 3}
    api.post("/pools", headers=party(), json=trip)
    result = api.post("/practice/pools", headers=rider, json=route).json()
    assert result["status"] == "proposed" and result["accepted_parties"] == 1
    assert result["total_seats"] == 4 and result["total_bags"] == 3
    assert api.get("/pools", headers=rider).json()["status"] == "idle"
    assert api.post("/pools", headers=party(), json=route).json()["status"] == "waiting"
    for action, status in [("accept", "connected"), ("here", "connected"), ("leave", "idle")]:
        response = api.patch(
            "/practice/pools",
            headers=rider,
            json={
                "ticket": result["ticket"],
                "proposal_id": result["proposal_id"],
                "action": action,
            },
        )
        assert response.json()["status"] == status


def test_no_demo_access_in_real_app():
    app = create_app(Settings(app_env="test", _env_file=None))
    with TestClient(app) as client:
        assert client.get("/pools").status_code == 401
        assert client.get("/pools", headers=party()).status_code == 503


def test_lifecycle(api, monkeypatch):
    monkeypatch.setattr(pools, "time", lambda: 100)
    a, b, c = party(), party(), party()

    def read(user):
        return api.get("/pools", headers=user).json()

    def act(user, ticket, action):
        return api.patch("/pools", headers=user, json=dict(ticket=ticket, action=action))

    first = api.post("/pools", headers=a, json=trip).json()
    assert first["status"] == "waiting"
    assert api.post("/pools", headers=a, json=trip).json() == first
    assert api.post("/pools", headers=a, json={**trip, "bags": 0}).status_code == 409
    second = api.post("/pools", headers=b, json=trip).json()
    assert second["status"] == "proposed" and not second["meeting_code"]
    assert act(c, first["ticket"], "accept").status_code == 409
    assert act(b, second["ticket"], "here").status_code == 409
    assert not act(a, first["ticket"], "accept").json()["meeting_code"]
    match = act(b, second["ticket"], "accept").json()
    assert match["meeting_code"] and match["meeting_code"] == read(a)["meeting_code"]
    assert first["ticket"] not in str(match)
    assert act(a, first["ticket"], "here").status_code == 200
    assert read(b)["other_signal"] == "here"
    assert read(c)["status"] == "idle"
    assert act(b, second["ticket"], "leave").status_code == 200
    assert read(a)["status"] == "idle"
    api.post("/pools", headers=a, json=trip)
    assert act(a, first["ticket"], "leave").status_code == 409
    monkeypatch.setattr(pools, "time", lambda: 1400)
    assert read(a)["status"] == "idle"


@pytest.mark.parametrize(
    "change", [{"terminal": "COK T3"}, {"destination": "Vyttila Hub"}, {"seats": 3}, {"bags": 3}]
)
def test_incompatible(api, change):
    assert api.post("/pools", headers=party(), json={**trip, "seats": 2}).status_code == 200
    assert (
        api.post("/pools", headers=party(), json={**trip, **change}).json()["status"] == "waiting"
    )
    assert api.post("/pools", headers=party(), json={**trip, "bags": -1}).status_code == 422


def test_simultaneous_searches(api):
    users = [party() for _ in range(5)]
    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(lambda u: api.post("/pools", headers=u, json=trip), users))
    assert all(r.status_code == 200 for r in results)
    states = [api.get("/pools", headers=u).json() for u in users]
    assert sorted(s["parties"] for s in states) == [2, 2, 3, 3, 3]
    assert len({s["proposal_id"] for s in states}) == 2


def test_group_expands_until_first_acceptance(api, monkeypatch):
    monkeypatch.setattr(pools, "time", lambda: 101)
    a, b, c, d, e = [party() for _ in range(5)]

    def join(user):
        return api.post("/pools", headers=user, json={**trip, "bags": 0}).json()

    first = join(a)
    proposal = join(b)
    monkeypatch.setattr(pools, "time", lambda: 111)
    join(c)
    full = join(d)
    assert full["expires"] == proposal["expires"] == 281
    assert len(full["peers"]) == 3 and full["total_seats"] == 4
    assert full["proposal_id"] != proposal["proposal_id"]
    assert join(e)["status"] == "waiting"
    decision = dict(ticket=first["ticket"], action="accept")
    assert api.patch("/pools", headers=a, json=decision).status_code == 409
    assert (
        api.patch(
            "/pools", headers=a, json={**decision, "proposal_id": proposal["proposal_id"]}
        ).status_code
        == 409
    )
    for i, user in enumerate([b, a, c, d], start=1):
        state = api.get("/pools", headers=user).json()
        assert state["accepted_parties"] == i - 1
        assert state["meeting_code"] is None
        assert all(peer["signal"] is None for peer in state["peers"])
        payload = dict(ticket=state["ticket"], proposal_id=state["proposal_id"], action="accept")
        saved = api.patch("/pools", headers=user, json=payload).json()
        assert saved["accepted_parties"] == i
        assert bool(saved["meeting_code"]) == (i == 4)
    monkeypatch.setattr(pools, "time", lambda: 120)
    replay = api.patch("/pools", headers=d, json=payload).json()
    assert replay["expires"] == saved["expires"] == 1911
    assert replay["signal"] is None and replay["other_signal"] is None
    assert all(peer["signal"] is None for peer in replay["peers"])
    assert api.patch("/pools", headers=d, json={**payload, "action": "here"}).status_code == 200
    for user in [a, b, c]:
        result = api.get("/pools", headers=user)
        assert "no-store" in result.headers["Cache-Control"]
        assert result.json()["meeting_code"] == saved["meeting_code"]
        assert sum(peer["signal"] == "here" for peer in result.json()["peers"]) == 1
        assert "profile_id" not in result.text and full["ticket"] not in result.text
    monkeypatch.setattr(pools, "time", lambda: 1911)
    assert api.get("/pools", headers=b).json()["status"] == "idle"
    assert api.patch("/pools", headers=d, json=payload).status_code == 409


def test_freeze_proposal_and_expire(api, monkeypatch):
    monkeypatch.setattr(pools, "time", lambda: 0)
    a, b, c = [party() for _ in range(3)]
    api.post("/pools", headers=a, json=trip)
    second = api.post("/pools", headers=b, json=trip).json()
    payload = {"action": "accept", "ticket": second["ticket"], "proposal_id": second["proposal_id"]}
    assert api.patch("/pools", headers=b, json=payload).status_code == 200
    assert api.post("/pools", headers=c, json=trip).json()["status"] == "waiting"
    monkeypatch.setattr(pools, "time", lambda: 180)
    assert api.get("/pools", headers=a).json()["status"] == "idle"
    assert api.patch("/pools", headers=b, json=payload).status_code == 409
    assert api.post("/pools", headers=b, json=trip).json()["parties"] == 2


def test_report_blocks_entire_pool_without_disclosing_reporter(api):
    a, b, c, d = [party() for _ in range(4)]
    first = api.post("/pools", headers=a, json=trip).json()
    stale = api.post("/pools", headers=b, json=trip).json()
    latest = api.post("/pools", headers=c, json=trip).json()
    report = dict(
        ticket=first["ticket"], action="report", reason="unsafe", proposal_id=latest["proposal_id"]
    )
    assert api.patch("/pools", headers=a, json={**report, "reason": None}).status_code == 422
    assert (
        api.patch(
            "/pools", headers=a, json={**report, "proposal_id": stale["proposal_id"]}
        ).status_code
        == 409
    )
    assert api.patch("/pools", headers=d, json=report).status_code == 409
    assert api.patch("/pools", headers=a, json=report).json()["status"] == "idle"
    assert api.patch("/pools", headers=a, json=report).status_code == 409
    for user in [b, c]:
        result = api.get("/pools", headers=user)
        assert result.json()["status"] == "idle" and "unsafe" not in result.text
    assert api.post("/pools", headers=b, json=trip).json()["status"] == "waiting"
    assert api.post("/pools", headers=d, json=trip).json()["status"] == "proposed"
    # A party must not be admitted to a larger group containing a blocked party.
    assert api.post("/pools", headers=a, json=trip).json()["status"] == "waiting"
    assert api.post("/pools", headers=c, json=trip).json()["parties"] == 3
    assert api.get("/pools", headers=a).json()["status"] == "waiting"
    assert api.get("/admin/pool-reports", headers=a).status_code == 404
    api.app.include_router(pools.admin_router)
    api.app.dependency_overrides[pools.admin] = lambda: pools.Profile(id=str(uuid4()), role="ADMIN")
    result = api.get("/admin/pool-reports")
    assert result.status_code == 200
    [item] = result.json()
    assert item["reason"] == "unsafe" and item["parties"] == 3 and item["status"] == "open"
    assert item["reporter_id"] == a["Authorization"][7:]
    assert set(item["reported_ids"]) == {b["Authorization"][7:], c["Authorization"][7:]}
    assert first["ticket"] not in result.text and trip["destination"] not in result.text
    for _ in range(2):
        resp = api.patch("/admin/pool-reports/" + item["id"], json={"status": "reviewed"})
        assert resp.json()["status"] == "reviewed"
    assert api.get("/admin/pool-reports?status=open").json() == []


def test_replay_and_rate_budget(api, monkeypatch):
    monkeypatch.setattr(pools, "time", lambda: 300)
    user = party()
    for _ in range(pools.MAX_STARTS_PER_HOUR):
        request = {**trip, "request_id": str(uuid4())}
        start = api.post("/pools", headers=user, json=request).json()
        assert api.post("/pools", headers=user, json=request).json() == start
        leave = dict(ticket=start["ticket"], action="leave")
        assert api.patch("/pools", headers=user, json=leave).status_code == 200
        assert api.post("/pools", headers=user, json=request).status_code == 409
    rejected = api.post("/pools", headers=user, json=trip)
    assert rejected.status_code == 429 and rejected.headers["Retry-After"] == "3600"
    monkeypatch.setattr(pools, "time", lambda: 3900)
    assert api.post("/pools", headers=user, json=trip).status_code == 200


def test_concurrent_replays_and_competing_routes(api):
    user = party()
    request = {**trip, "request_id": str(uuid4())}
    with ThreadPoolExecutor(max_workers=8) as workers:
        responses = list(
            workers.map(lambda _: api.post("/pools", headers=user, json=request), range(12))
        )
    assert all(r.status_code == 200 for r in responses)
    assert len({r.json()["ticket"] for r in responses}) == 1
    assert (
        api.post("/pools", headers=user, json={**request, "terminal": "COK T3"}).status_code == 409
    )
    assert api.post("/pools", headers=party(), json={**trip, "women_only": True}).status_code == 422


def test_competing_accept_and_expansion(api):
    a, b, c = [party() for _ in range(3)]
    api.post("/pools", headers=a, json=trip)
    proposal = api.post("/pools", headers=b, json=trip).json()
    decision = dict(ticket=proposal["ticket"], proposal_id=proposal["proposal_id"], action="accept")
    with ThreadPoolExecutor(max_workers=2) as workers:
        accept = workers.submit(api.patch, "/pools", headers=b, json=decision)
        join = workers.submit(api.post, "/pools", headers=c, json=trip)
        status = accept.result().status_code
        other = join.result().json()
    final = api.get("/pools", headers=b).json()
    assert status in {200, 409}
    if status == 200:
        assert final["parties"] == 2 and other["status"] == "waiting"
    else:
        assert final["parties"] == 3 and not final["accepted"]


def test_authenticated_filter_and_operator_privileges(tmp_path):
    from connected import create_pilot

    settings = Settings(
        _env_file=None,
        clerk_issuer="https://example.com",
        app_env="test",
        bootstrap_admin_subject="operator",
    )
    app = create_pilot(tmp_path / "pilot.db", settings)
    app.include_router(pools.admin_router)

    def identity(request: Request):
        return Identity(request.headers["X-Test-Subject"])

    app.dependency_overrides[verify_token] = identity
    with TestClient(app) as client:
        a, b, c = [{"X-Test-Subject": s} for s in ["one", "two", "three"]]
        for user in [a, b, c]:
            assert (
                client.post("/me/role", headers=user, json={"role": "PASSENGER"}).status_code == 200
            )
        assert client.get("/admin/pool-reports", headers=a).status_code == 403
        assert (
            client.get("/admin/pool-reports", headers={"X-Test-Subject": "operator"}).status_code
            == 200
        )
        restricted = {**trip, "women_only": True}
        assert client.post("/pools", headers=b, json=restricted).status_code == 422
        for user in (a, b):
            assert (
                client.patch(
                    "/me",
                    headers=user,
                    json={"display_name": "Tester", "women_only_eligible": True},
                ).status_code
                == 200
            )
        assert client.post("/pools", headers=a, json=restricted).json()["status"] == "waiting"
        assert client.post("/pools", headers=c, json=trip).json()["status"] == "waiting"
        assert client.post("/pools", headers=b, json=restricted).json()["status"] == "proposed"
        assert client.get("/pools", headers=c).json()["status"] == "waiting"
    app.state.engine.dispose()


@pytest.fixture
def pool_postgres():
    """Ephemeral loopback cluster. Never read DATABASE_URL or TEST_DATABASE_URL."""
    if os.getenv("KOOTU_POOL_POSTGRES") != "1":
        pytest.skip("Opt in with KOOTU_POOL_POSTGRES=1 and PostgreSQL command line tools")
    with TemporaryDirectory(prefix="kootu-pg-") as folder:
        base = Path(folder)
        src, secret = base / "cluster", base / "password"
        secret.write_text(secrets.token_urlsafe(32))
        secret.chmod(0o600)
        subprocess.run(
            [
                "initdb",
                "-D",
                src,
                "-U",
                "test",
                "--auth=scram-sha-256",
                "--pwfile=" + str(secret),
                "--no-locale",
                "--encoding=UTF8",
            ],
            check=True,
        )
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        cmd = ["pg_ctl", "-D", src, "-w", "-t", "30"]
        try:
            subprocess.run(
                [*cmd, "-l", base / "pg.log", "-o", f"-h 127.0.0.1 -p {port}", "start"],
                check=True,
            )
            yield URL.create(
                "postgresql+psycopg",
                username="test",
                password=secret.read_text(),
                host="127.0.0.1",
                port=port,
                database="postgres",
            )
        finally:
            if (src / "postmaster.pid").is_file():
                subprocess.run([*cmd, "-m", "fast", "stop"], check=True)


def test_postgres_pool_burst(pool_postgres):
    """Pool-only coverage independent of PostGIS and the fleet schema."""
    app = create_app(
        Settings(
            app_env="test",
            _env_file=None,
            bootstrap_admin_subject="operator",
            database_url=pool_postgres.render_as_string(hide_password=False),
        )
    )
    engine = app.state.engine
    migrations = Path(__file__).resolve().parents[2] / "database/migrations"
    pools.Profile.__table__.create(engine)
    with engine.begin() as conn:
        for name in ["202612270001_taxi_pool.sql", "202612280001_pool_consent.sql"]:
            conn.exec_driver_sql(
                (migrations / name).read_text(encoding="utf-8"),
                execution_options={"no_parameters": True},
            )

    def identity(request: Request):
        return Identity(request.headers["X-Test-Subject"])

    app.dependency_overrides[verify_token] = identity
    with TestClient(app) as client:
        users = [{"X-Test-Subject": f"test{i}"} for i in range(200)]

        def register(headers):
            assert (
                client.post("/me/role", headers=headers, json={"role": "PASSENGER"}).status_code
                == 200
            )

        def join(headers):
            response = client.post("/pools", headers=headers, json={**trip, "bags": 0})
            assert response.status_code == 200

        def inspect(headers):
            result = client.get("/pools", headers=headers).json()
            assert result["parties"] == 4
            return result

        def accept(headers, proposal):
            decision = dict(
                ticket=proposal["ticket"], proposal_id=proposal["proposal_id"], action="accept"
            )
            assert client.patch("/pools", headers=headers, json=decision).status_code == 200

        with ThreadPoolExecutor(max_workers=16) as workers:
            list(workers.map(register, users))
            start = monotonic()
            list(workers.map(join, users))
            print(f"200 admissions across 16 workers took {monotonic() - start:.3f}s")
            states = list(workers.map(inspect, users))
            assert len({s["proposal_id"] for s in states}) == 50
            list(workers.map(accept, users, states))
            final = list(workers.map(inspect, users))
        assert all(s["status"] == "connected" and s["meeting_code"] for s in final)
        report = dict(
            ticket=final[0]["ticket"],
            proposal_id=final[0]["proposal_id"],
            action="report",
            reason="spam",
        )
        assert client.patch("/pools", headers=users[0], json=report).status_code == 200
        operator = {"X-Test-Subject": "operator"}
        path = "/admin/pool-reports"
        [item] = client.get(path, headers=operator).json()
        assert len(item["reported_ids"]) == 3
        review = client.patch(
            path + "/" + item["id"], headers=operator, json={"status": "reviewed"}
        )
        assert review.status_code == 200 and review.json()["status"] == "reviewed"
    engine.dispose()


def test_join_at_end_of_window_still_gets_full_consent_period(api, monkeypatch):
    monkeypatch.setattr(pools, "time", lambda: 0)
    api.post("/pools", headers=party(), json=trip)
    monkeypatch.setattr(pools, "time", lambda: 1199)
    joined = api.post("/pools", headers=party(), json=trip).json()
    assert joined["status"] == "proposed" and joined["expires"] == 1379


@pytest.mark.skipif(not os.getenv("TEST_DATABASE_URL"), reason="Needs disposable fleet database")
def test_pool_maintenance_purges_expired_rows(client):
    from sqlalchemy import text

    from app.services.flight_updates import maintain_rides

    engine = client.app.state.engine
    assert client.post("/me/role", json={"role": "PASSENGER"}).status_code == 200
    assert client.post("/pools", json=trip).status_code == 200
    with engine.begin() as db:
        db.execute(text("UPDATE taxi_pool SET expires=1"))
        db.execute(text("UPDATE taxi_pool_attempt SET expires=1"))
    maintain_rides(engine, client.app.state.settings)
    with engine.connect() as db:
        assert db.scalar(text("SELECT count(*) FROM taxi_pool")) == 0
        assert db.scalar(text("SELECT count(*) FROM taxi_pool_attempt")) == 0
