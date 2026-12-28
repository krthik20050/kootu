from fastapi.testclient import TestClient

from app.core.auth import Identity, verify_token
from app.core.config import Settings
from connected import create_pilot


def test_pilot_uses_clerk_and_a_separate_database(tmp_path):
    settings = Settings(_env_file=None, clerk_issuer="https://example.com", app_env="test")
    app = create_pilot(tmp_path / "pilot.db", settings)
    with TestClient(app) as client:
        assert client.get("/me").status_code == 401
        assert client.get("/pools").status_code == 401
        assert client.get("/ride-requests").status_code == 404
        app.dependency_overrides[verify_token] = lambda: Identity("local-user")
        assert client.get("/me").json()["role"] == "UNASSIGNED"
        assert client.get("/pools").status_code == 403
        assert client.post("/me/role", json={"role": "PASSENGER"}).status_code == 200
        assert client.get("/pools").json()["status"] == "idle"
    app.state.engine.dispose()
