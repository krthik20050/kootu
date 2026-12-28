"""Consent-based matching for parties ready to take a shared taxi now."""

from time import time
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import (
    BigInteger,
    ForeignKey,
    String,
    case,
    delete,
    func,
    or_,
    select,
    text,
    union_all,
)
from sqlalchemy.orm import Mapped, Session, aliased, mapped_column

from app.airport_catalog import Destination, Terminal
from app.core.auth import admin, passenger
from app.core.database import Base, get_session
from app.models.domain import Profile, new_id

Signal = Literal["walking", "here", "delayed"]
Reason = Literal["unsafe", "spam", "no_show"]
ReportStatus = Literal["open", "reviewed"]
SEARCH_SECONDS = 1200
PROPOSAL_SECONDS = 180
MEETING_SECONDS = 1800
MAX_SEATS = 4
MAX_BAGS = 3
MAX_STARTS_PER_HOUR = 12


def no_cache(response: Response):
    response.headers["Cache-Control"] = "private, no-store"


router = APIRouter(prefix="/pools", tags=["shared taxi"], dependencies=[Depends(no_cache)])


admin_router = APIRouter(
    prefix="/admin/pool-reports",
    tags=["shared taxi reports"],
    dependencies=[Depends(no_cache), Depends(admin)],
)


class PoolReport(Base):
    __tablename__ = "taxi_pool_report"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    reporter_id: Mapped[str] = mapped_column(ForeignKey("profiles.id"))
    reason: Mapped[str]
    created_at: Mapped[int] = mapped_column(BigInteger)
    status: Mapped[str] = mapped_column(default="open")
    reviewed_by: Mapped[str | None] = mapped_column(ForeignKey("profiles.id"))
    reviewed_at: Mapped[int | None] = mapped_column(BigInteger)


class PoolBlock(Base):
    __tablename__ = "taxi_pool_block"
    reporter_id: Mapped[str] = mapped_column(ForeignKey("profiles.id"), primary_key=True)
    reported_id: Mapped[str] = mapped_column(ForeignKey("profiles.id"), primary_key=True)
    report_id: Mapped[str | None] = mapped_column(ForeignKey("taxi_pool_report.id"))


class PoolReportView(BaseModel):
    id: str
    reason: Reason
    created_at: int
    parties: int
    status: ReportStatus
    reporter_id: str
    reported_ids: list[str]


class ReportReview(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal["reviewed"]


class Entry(Base):
    __tablename__ = "taxi_pool"
    profile_id: Mapped[str] = mapped_column(ForeignKey("profiles.id"), primary_key=True)
    ticket: Mapped[str] = mapped_column(String(36), unique=True, default=new_id)
    request_id: Mapped[str | None] = mapped_column(String(36))
    terminal: Mapped[str]
    destination: Mapped[str]
    seats: Mapped[int]
    bags: Mapped[int]
    women_only: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[int] = mapped_column(BigInteger)
    expires: Mapped[int] = mapped_column(BigInteger)
    # pair is the original private database grouping key. Never expose it as the revision.
    pair: Mapped[str | None] = mapped_column(String(36), index=True)
    proposal_id: Mapped[str | None] = mapped_column(String(36))
    expected_parties: Mapped[int] = mapped_column(default=1)
    accepted: Mapped[bool] = mapped_column(default=False)
    signal: Mapped[str | None]


class PoolAttempt(Base):
    """Minimal replay ledger. Retain no route, preferences or meeting code here."""

    __tablename__ = "taxi_pool_attempt"
    profile_id: Mapped[str] = mapped_column(ForeignKey("profiles.id"), primary_key=True)
    request_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    expires: Mapped[int] = mapped_column(BigInteger)


class Search(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    terminal: Terminal
    destination: Destination
    seats: int = Field(ge=1, le=3)
    bags: int = Field(ge=0, le=MAX_BAGS)
    women_only: bool = False
    request_id: str | None = Field(
        default=None,
        pattern=r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    )


class Decision(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ticket: str = Field(min_length=36, max_length=36)
    action: Literal["accept", "leave", "walking", "here", "delayed", "report"]
    reason: Reason | None = None
    proposal_id: str | None = Field(default=None, min_length=36, max_length=36)


class PoolPeer(BaseModel):
    seats: int
    bags: int
    accepted: bool
    signal: Signal | None = None


class PoolState(BaseModel):
    status: Literal["idle", "waiting", "proposed", "connected"] = "idle"
    ticket: str | None = None
    search: Search | None = None
    expires: int | None = None
    other_seats: int | None = None
    other_bags: int | None = None
    accepted: bool = False
    signal: Signal | None = None
    other_signal: Signal | None = None
    meeting_code: str | None = None
    proposal_id: str | None = None
    parties: int = 0
    accepted_parties: int = 0
    total_seats: int = 0
    total_bags: int = 0
    peers: list[PoolPeer] = Field(default_factory=list)
    server_time: int = 0


def members(session: Session, owner: str, now: int) -> list[Entry]:
    # One statement gives a consistent read even during another passenger's cancellation.
    own = aliased(Entry)
    group = select(own.pair).where(own.profile_id == owner, own.expires > now).scalar_subquery()
    return list(
        session.scalars(
            select(Entry)
            .where(Entry.expires > now, or_(Entry.profile_id == owner, Entry.pair == group))
            .order_by((Entry.profile_id == owner).desc(), Entry.created_at, Entry.ticket)
            .execution_options(populate_existing=True)
        )
    )


def state(rows: list[Entry], now: int) -> PoolState:
    if not rows or len(rows) != rows[0].expected_parties:
        return PoolState(server_time=now)
    own, *others = rows
    result = PoolState(
        status="waiting",
        server_time=now,
        ticket=own.ticket,
        expires=own.expires,
        search=Search.model_validate(own, from_attributes=True),
        parties=len(rows),
        total_seats=sum(row.seats for row in rows),
        total_bags=sum(row.bags for row in rows),
    )
    if not others:
        return result
    result.status = "proposed"
    result.proposal_id = own.proposal_id
    result.accepted = own.accepted
    result.accepted_parties = sum(row.accepted for row in rows)
    result.other_seats = result.total_seats - own.seats
    result.other_bags = result.total_bags - own.bags
    connected = result.accepted_parties == len(rows)
    result.peers = [
        PoolPeer(
            seats=peer.seats,
            bags=peer.bags,
            accepted=peer.accepted,
            signal=peer.signal if connected else None,
        )
        for peer in others
    ]
    if connected and own.pair:
        result.status = "connected"
        result.meeting_code = own.pair[:6].upper()
        result.signal = own.signal
        result.other_signal = others[0].signal if len(others) == 1 else None
    return result


def lock_owner(session: Session, profile: Profile) -> None:
    if session.get_bind().dialect.name == "postgresql":
        # Lock order is always owner then route. A second device cannot join two queues.
        # Advisory locks don't block a report's foreign key checks against peers.
        session.execute(
            text("SELECT pg_advisory_xact_lock(27122602, hashtext(:owner))"),
            {"owner": profile.id},
        )
    elif not session.connection().connection.driver_connection.in_transaction:
        # SQLite's default driver delays BEGIN until the first write, even after a SELECT.
        session.execute(text("BEGIN IMMEDIATE"))


def lock_route(session: Session, route: Search | Entry) -> int:
    if session.get_bind().dialect.name == "postgresql":
        session.execute(
            text("SELECT pg_advisory_xact_lock(27122601, hashtext(:queue))"),
            {"queue": f"{route.terminal}|{route.destination}|{int(route.women_only)}"},
        )
        return session.scalar(text("SELECT floor(extract(epoch from clock_timestamp()))::bigint"))
    return int(time())


def same_queue(route: Search):
    return (
        Entry.terminal == route.terminal,
        Entry.destination == route.destination,
        Entry.women_only == route.women_only,
    )


def record_start(session: Session, owner: str, request_id: str | None, now: int) -> None:
    scope = PoolAttempt.profile_id == owner
    session.execute(delete(PoolAttempt).where(scope, PoolAttempt.expires <= now))
    attempts = list(session.scalars(select(PoolAttempt).where(scope)))
    if request_id and any(a.request_id == request_id for a in attempts):
        raise HTTPException(409, "That search has ended. Start a new search.")
    if len(attempts) >= MAX_STARTS_PER_HOUR:
        wait = min(a.expires for a in attempts) - now
        raise HTTPException(
            429, "Too many searches. Try again later.", headers={"Retry-After": str(wait)}
        )
    session.add(
        PoolAttempt(profile_id=owner, request_id=request_id or new_id(), expires=now + 3600)
    )


def candidate(session: Session, owner: str, body: Search, now: int) -> list[Entry]:
    # Evaluate whole groups, including accepted rows. Filtering out accepted members
    # before grouping would allow an extra person to join an already-frozen proposal.
    key = func.coalesce(Entry.pair, Entry.ticket)
    blocked = union_all(
        select(PoolBlock.reported_id).where(PoolBlock.reporter_id == owner),
        select(PoolBlock.reporter_id).where(PoolBlock.reported_id == owner),
    )
    frozen = or_(Entry.accepted, Entry.profile_id.in_(blocked))
    chosen = session.scalar(
        select(key)
        .where(
            *same_queue(body),
            Entry.expires > now,
            or_(Entry.pair.is_(None), Entry.expires > now + 60),
        )
        .group_by(key)
        .having(
            func.count() == func.max(Entry.expected_parties),
            func.max(case((frozen, 1), else_=0)) == 0,
            func.sum(Entry.seats) + body.seats <= MAX_SEATS,
            func.sum(Entry.bags) + body.bags <= MAX_BAGS,
        )
        .order_by(func.min(Entry.created_at), key)
        .limit(1)
    )
    if chosen is None:
        return []
    return list(
        session.scalars(
            select(Entry)
            .where(*same_queue(body), key == chosen)
            .order_by(Entry.created_at, Entry.ticket)
        )
    )


@router.get("", response_model=PoolState)
def current(
    profile: Profile = Depends(passenger),
    session: Session = Depends(get_session, scope="function"),
) -> PoolState:
    now = int(time())
    return state(members(session, profile.id, now), now)


@router.post("", response_model=PoolState)
def join(
    body: Search,
    profile: Profile = Depends(passenger),
    session: Session = Depends(get_session, scope="function"),
) -> PoolState:
    lock_owner(session, profile)
    if body.women_only and not profile.women_only_eligible:
        raise HTTPException(422, "Confirm eligibility for all passengers in your profile first.")
    now = lock_route(session, body)
    old = members(session, profile.id, now)
    if old and len(old) == old[0].expected_parties:
        if Search.model_validate(old[0], from_attributes=True) != body:
            raise HTTPException(409, "Leave your current search first.")
        return state(old, now)
    # Remove only this owner's expired or incomplete entry. Maintenance purges the rest.
    session.execute(delete(Entry).where(Entry.profile_id == profile.id))
    record_start(session, profile.id, body.request_id, now)
    group = candidate(session, profile.id, body, now)
    entry = Entry(
        profile_id=profile.id, created_at=now, expires=now + SEARCH_SECONDS, **body.model_dump()
    )
    if group:
        pair = group[0].pair or new_id()
        revision = new_id()
        deadline = group[0].expires if group[0].pair else now + PROPOSAL_SECONDS
        for member in [entry, *group]:
            member.pair = pair
            member.proposal_id = revision
            member.expected_parties = len(group) + 1
            member.expires = deadline
    session.add(entry)
    session.flush()
    return state([entry, *group], now)


@router.patch("", response_model=PoolState)
def decide(
    body: Decision,
    profile: Profile = Depends(passenger),
    session: Session = Depends(get_session, scope="function"),
) -> PoolState:
    lock_owner(session, profile)
    previous = session.get(Entry, profile.id)
    ended = HTTPException(409, "This search ended. Refresh to check your current search.")
    if previous is None or previous.ticket != body.ticket:
        raise ended
    now = lock_route(session, previous)
    rows = members(session, profile.id, now)
    if not rows or rows[0].ticket != body.ticket:
        raise ended
    if body.action == "report":
        if not body.reason:
            raise HTTPException(422, "Choose a report reason.")
        if (
            len(rows) < 2
            or len(rows) != rows[0].expected_parties
            or not body.proposal_id
            or body.proposal_id != rows[0].proposal_id
        ):
            raise HTTPException(409, "Your group changed. Refresh before reporting.")
        report = PoolReport(reporter_id=profile.id, reason=body.reason, created_at=now)
        session.add(report)
        session.flush()
        for peer in rows[1:]:
            session.add(
                PoolBlock(reporter_id=profile.id, reported_id=peer.profile_id, report_id=report.id)
            )
    if body.action in {"leave", "report"}:
        for row in rows:
            session.delete(row)
        return PoolState(server_time=now)
    entry = rows[0]
    if len(rows) != entry.expected_parties:
        raise ended
    if len(rows) < 2:
        raise HTTPException(409, "Wait for a proposal first.")
    if body.action == "accept":
        # Original clients did not send a revision for two-party proposals.
        if (body.proposal_id or len(rows) > 2) and body.proposal_id != entry.proposal_id:
            raise HTTPException(409, "Your group changed. Refresh and review everyone first.")
        if not entry.accepted:
            entry.accepted = True
            if all(row.accepted for row in rows):
                for row in rows:
                    row.expires = now + MEETING_SECONDS
    elif all(row.accepted for row in rows):
        entry.signal = body.action
    else:
        raise HTTPException(409, "Everyone must agree before sharing updates.")
    session.flush()
    return state(rows, now)


def report_views(session: Session, reports: list[PoolReport]) -> list[PoolReportView]:
    if not reports:
        return []
    actors = {report.id: [] for report in reports}
    for block in session.scalars(
        select(PoolBlock)
        .where(PoolBlock.report_id.in_(list(actors)))
        .order_by(PoolBlock.reported_id)
    ):
        actors[block.report_id].append(block.reported_id)
    return [
        PoolReportView(
            id=report.id,
            reason=report.reason,
            status=report.status,
            created_at=report.created_at,
            reporter_id=report.reporter_id,
            reported_ids=actors[report.id],
            parties=len(actors[report.id]) + 1,
        )
        for report in reports
    ]


@admin_router.get("", response_model=list[PoolReportView])
def reports(
    status: ReportStatus | None = None,
    offset: int = Query(0, ge=0, le=100000),
    limit: int = Query(50, ge=1, le=100),
    session: Session = Depends(get_session, scope="function"),
) -> list[PoolReportView]:
    query = select(PoolReport)
    if status:
        query = query.where(PoolReport.status == status)
    query = (
        query.order_by(PoolReport.status, PoolReport.created_at.desc(), PoolReport.id)
        .offset(offset)
        .limit(limit)
    )
    return report_views(session, list(session.scalars(query)))


@admin_router.patch("/{report_id}", response_model=PoolReportView)
def review_report(
    report_id: str,
    body: ReportReview,
    operator: Profile = Depends(admin),
    session: Session = Depends(get_session, scope="function"),
) -> PoolReportView:
    report = session.get(PoolReport, report_id, with_for_update=True)
    if not report:
        raise HTTPException(404, "Report not found.")
    if report.status != body.status:
        report.status = body.status
        report.reviewed_by = operator.id
        report.reviewed_at = int(time())
    return report_views(session, [report])[0]
