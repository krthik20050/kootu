"""Loopback-only, disposable multi-browser demo. Never imported by app.main."""

from pathlib import Path
from random import randint
from tempfile import TemporaryDirectory
from typing import Annotated
from uuid import UUID, uuid4

import uvicorn
from fastapi import Depends, FastAPI, Header
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool

from app.api import pools
from app.api.airport import install_demo_airport
from app.api.pools import Entry, PoolAttempt, PoolBlock, PoolReport, router
from app.core.auth import passenger
from app.core.database import get_session
from app.models.domain import Profile


def guest(authorization: Annotated[str, Header(pattern=r"^Bearer [a-f0-9-]{36}$")]) -> Profile:
    from fastapi import HTTPException

    try:
        return Profile(id=str(UUID(authorization[7:])), role="PASSENGER")
    except ValueError as error:
        raise HTTPException(401, "Invalid demo session") from error


def sandbox(path: Path) -> FastAPI:
    app = FastAPI()
    app.state.engine = create_engine(f"sqlite:///{path.as_posix()}")
    for model in (Entry, PoolAttempt, PoolReport, PoolBlock):
        model.__table__.create(app.state.engine)
    install_demo_airport(app)
    app.dependency_overrides[passenger] = guest
    app.include_router(router)
    # Practice uses a separate database. Simulated parties never enter the shared queue.
    practice = FastAPI()
    practice.state.engine = create_engine(
        f"sqlite:///{path.with_suffix('.practice.sqlite').as_posix()}", poolclass=NullPool
    )
    for model in (Entry, PoolAttempt, PoolReport, PoolBlock):
        model.__table__.create(practice.state.engine)
    practice.dependency_overrides[passenger] = guest
    practice.get("/pools")(pools.current)
    practice.patch("/pools")(pools.decide)

    @practice.post("/pools")
    def rehearse(
        body: pools.Search,
        owner: Profile = Depends(passenger),
        session: Session = Depends(get_session, scope="function"),
    ) -> pools.PoolState:
        first = pools.join(body, owner, session)
        if first.status == "waiting":
            partner = Profile(id=str(uuid4()), role="PASSENGER")
            match = pools.join(
                pools.Search(
                    terminal=body.terminal,
                    destination=body.destination,
                    seats=randint(1, min(2, 4 - body.seats)),
                    bags=randint(0, min(2, 3 - body.bags)),
                ),
                partner,
                session,
            )
            pools.decide(
                pools.Decision(ticket=match.ticket, proposal_id=match.proposal_id, action="accept"),
                partner,
                session,
            )
        return pools.current(owner, session)

    app.mount("/practice", practice)
    return app


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        demo = sandbox(Path(directory) / "demo.sqlite")
        try:
            uvicorn.run(demo, host="127.0.0.1", port=8126, access_log=False)
        finally:
            demo.state.engine.dispose()
