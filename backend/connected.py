"""Loopback pilot with real Clerk verification. No anonymous fallback or fleet access."""

import logging
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock
from time import time

import uvicorn
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from jwt import PyJWKClient
from sqlalchemy import create_engine

from app.api import airport, passengers, pools
from app.core.auth import Identity, verify_token
from app.core.config import Settings
from app.core.database import Base
from app.core.rate_limit import provider_budget
from app.main import validation_error_handler
from app.schemas.responses import ProfileResponse


def create_pilot(path: Path, settings: Settings) -> FastAPI:
    if not settings.clerk_issuer:
        raise RuntimeError("Set CLERK_ISSUER in backend/.env to use connected mode.")
    app = FastAPI(title="Kootu local passenger pilot")
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.state.settings = settings
    app.state.jwks_client = PyJWKClient(settings.clerk_issuer + "/.well-known/jwks.json", timeout=8)
    engine = app.state.engine = create_engine(f"sqlite:///{path.as_posix()}")
    tables = [
        t
        for t in Base.metadata.tables.values()
        if t.name == "profiles" or t.name.startswith("taxi_pool")
    ]
    Base.metadata.create_all(engine, tables=tables)
    app.get("/me", response_model=ProfileResponse)(passengers.me)
    app.post("/me/role", response_model=ProfileResponse)(passengers.choose_role)
    app.patch("/me", response_model=ProfileResponse)(passengers.update_me)
    app.include_router(pools.router)
    app.include_router(airport.router)
    # Cap local account use independently of production provider_usage.
    counts: dict[tuple[str, str, int], int] = {}
    lock = Lock()

    def local_limit(request: Request, identity: Identity = Depends(verify_token)):
        key = (identity.subject, request.url.path, int(time()) // 3600)
        with lock:
            counts[key] = counts.get(key, 0) + 1
            if counts[key] > 30:
                raise HTTPException(429, "Local pilot limit reached for this hour.")

    app.dependency_overrides[provider_budget] = local_limit
    return app


if __name__ == "__main__":
    logging.getLogger("httpx2").setLevel(logging.WARNING)
    config = Settings(
        app_env="development",
        frontend_url="http://127.0.0.1:3322",
        database_url=None,
        bootstrap_admin_subject="",
    )
    with TemporaryDirectory() as folder:
        pilot = create_pilot(Path(folder) / "local.db", config)
        try:
            uvicorn.run(pilot, host="127.0.0.1", port=8124, access_log=False)
        finally:
            pilot.state.engine.dispose()
