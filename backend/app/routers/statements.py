import json
from datetime import date
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from pydantic import TypeAdapter
from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy import select, text

from app.db.models import Period
from app.db.repositories import Conflict, flush
from app.db.schema_v1 import accounts, events, findings, statements as st
from app.db.session import DB
from app.routers.auth import Current, authorize
from app.routers.businesses import Access, Edit, Manage, Page, Read, resource
from app.routers.financial_router import FinancialRoute
from app.schemas.statements import (
    AccountOut, Comparison, Detail, EventOut, LineOut, SavedFinding, Snapshot, StatementOut,
)
from app.schemas.platform import PeriodOut
from app.schemas.statements import Batch, Create, Edit as Notes, Kind, Line, Reason
from app.services import analysis, statements as service

router = APIRouter(prefix="/api/v1/businesses/{business_id}", tags=["Financial reporting"],
                   route_class=FinancialRoute)
P = "/periods/{period_id}"
S = P + "/statements"
R = S + "/{statement_id}"
Owner = Annotated[Access, Depends(authorize("owner", write=True))]
Version = Annotated[int, Query(ge=1)]


def encode(value):
    """Encode finite Decimal tokens exactly. Delegate all string escaping to json."""
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError("Non-finite result")
        return str(value)
    if isinstance(value, (UUID, date)):
        return json.dumps(str(value))
    if isinstance(value, dict):
        return "{" + ",".join(json.dumps(k) + ":" + encode(v) for k, v in value.items()) + "}"
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(map(encode, value)) + "]"
    return json.dumps(value, allow_nan=False)


def response(value, status=200):
    return Response(encode(value), status_code=status, media_type="application/json")


def checked(model, value, status=200):
    adapter = TypeAdapter(model)
    validated = adapter.validate_python(value)
    return response(adapter.dump_python(validated, exclude_unset=True), status)


def collection(model, db, query, page, order):
    offset, limit = page
    return checked(model, [dict(x) for x in db.execute(query.order_by(*order).offset(offset).limit(limit)).mappings()])


def period(db, access, key):
    return resource(db, Period, access, key)


@router.get("/financial-accounts", response_model=list[AccountOut])
def definitions(access: Read, db: DB, bounds: Page, statement_type: Kind | None = None):
    query = select(accounts)
    if statement_type:
        query = query.filter_by(statement_type=statement_type)
    return collection(list[AccountOut], db, query, bounds, (accounts.c.code, accounts.c.id))


@router.get("/financial-accounts/{code}", response_model=AccountOut)
def definition(code: str, access: Read, db: DB):
    return checked(AccountOut, dict(service.required(db.execute(select(accounts).filter_by(
        code=code, taxonomy_version="1")).mappings().first())))


@router.post(P + "/reopen", response_model=PeriodOut)
def reopen(period_id: UUID, data: Reason, access: Owner, db: DB, user: Current):
    p = period(db, access, period_id)
    if p.status != "closed":
        raise Conflict
    db.execute(text("SELECT set_config('afi.reason', :reason, true)"), {"reason": data.reason})
    p.status = "open"
    flush(db)
    service.audit(db, p, user, "period_reopened", old="closed", reason=data.reason)
    return p


@router.post(S, status_code=201, response_model=Detail)
def create(period_id: UUID, access: Edit, db: DB, user: Current, data: Create):
    return checked(Detail, service.create(db, access[0], period(db, access, period_id), user, data), 201)


@router.get(S, response_model=list[StatementOut])
def listing(period_id: UUID, access: Read, db: DB, bounds: Page, statement_type: Kind | None = None):
    query = select(st).where(service.scoped(st, period(db, access, period_id)))
    if statement_type:
        query = query.filter_by(statement_type=statement_type)
    return collection(list[StatementOut], db, query, bounds, (st.c.created_at, st.c.id))


def context(db, access, period_id, statement_id):
    p = period(db, access, period_id)
    return p, service.fetch(db, p, statement_id)


@router.get(R, response_model=Detail)
def retrieve(period_id: UUID, statement_id: UUID, access: Read, db: DB):
    return checked(Detail, service.detail(db, *context(db, access, period_id, statement_id)))


@router.patch(R, response_model=Detail)
def edit(period_id: UUID, statement_id: UUID, access: Edit, db: DB, user: Current,
         version: Version, data: Notes):
    p, item = context(db, access, period_id, statement_id)
    return checked(Detail, service.edit(db, p, user, item, version, notes=data.notes))


@router.get(R + "/lines", response_model=list[LineOut])
def lines(period_id: UUID, statement_id: UUID, access: Read, db: DB, bounds: Page):
    records = service.rows(db, *context(db, access, period_id, statement_id))
    offset, limit = bounds
    return checked(list[LineOut], [dict(x) for x in records[offset:offset+limit]])


@router.post(R + "/lines", status_code=201, response_model=Detail)
def add(period_id: UUID, statement_id: UUID, access: Edit, db: DB, user: Current,
        version: Version, data: Line):
    p, item = context(db, access, period_id, statement_id)
    return checked(Detail, service.edit(db, p, user, item, version, data), 201)


@router.patch(R + "/lines/{line_id}", response_model=Detail)
def patch(period_id: UUID, statement_id: UUID, line_id: UUID, access: Edit, db: DB,
          user: Current, version: Version, data: Line):
    p, item = context(db, access, period_id, statement_id)
    return checked(Detail, service.edit(db, p, user, item, version, data, line_id))


@router.delete(R + "/lines/{line_id}", status_code=204)
def remove(period_id: UUID, statement_id: UUID, line_id: UUID, access: Edit, db: DB,
           user: Current, version: Version):
    p, item = context(db, access, period_id, statement_id)
    service.edit(db, p, user, item, version, key=line_id)


@router.post(R + "/validate", response_model=list[SavedFinding])
def validate(period_id: UUID, statement_id: UUID, access: Edit, db: DB, user: Current):
    p, item = context(db, access, period_id, statement_id)
    return checked(list[SavedFinding], service.validate(db, p, user, item))


@router.get(R + "/validation-results", response_model=list[SavedFinding])
def results(period_id: UUID, statement_id: UUID, access: Read, db: DB, bounds: Page):
    p, item = context(db, access, period_id, statement_id)
    return collection(list[SavedFinding], db, select(findings).where(service.scoped(findings, p),
        findings.c.statement_id == item.id), bounds, (findings.c.created_at, findings.c.id))


@router.post(R + "/submit", response_model=StatementOut)
def submit(period_id: UUID, statement_id: UUID, access: Edit, db: DB, user: Current, version: Version):
    p, item = context(db, access, period_id, statement_id)
    if item.version != version:
        raise Conflict
    return checked(StatementOut, service.decide(db, p, user, [item], "submitted")[0])


@router.post(R + "/approve", response_model=StatementOut)
def approve(period_id: UUID, statement_id: UUID, access: Manage, db: DB, user: Current):
    p, item = context(db, access, period_id, statement_id)
    return checked(StatementOut, service.decide(db, p, user, [item], "approved")[0])


@router.post(S + "/approve-batch", response_model=list[StatementOut])
def batch(period_id: UUID, access: Manage, db: DB, user: Current, data: Batch):
    p = period(db, access, period_id)
    items = [service.fetch(db, p, key) for key in data.statement_ids]
    return checked(list[StatementOut], service.decide(db, p, user, items, "approved"))


@router.post(R + "/reject", response_model=StatementOut)
def reject(period_id: UUID, statement_id: UUID, access: Manage, db: DB, user: Current, data: Reason):
    p, item = context(db, access, period_id, statement_id)
    return checked(StatementOut, service.decide(db, p, user, [item], "rejected", data.reason)[0])


@router.post(R + "/revisions", status_code=201, response_model=Detail)
def revise(period_id: UUID, statement_id: UUID, access: Edit, db: DB, user: Current):
    p, item = context(db, access, period_id, statement_id)
    return checked(Detail, service.create(db, access[0], p, user, None, item), 201)


@router.get(R + "/revisions", response_model=list[StatementOut])
def revisions(period_id: UUID, statement_id: UUID, access: Read, db: DB, bounds: Page):
    p, item = context(db, access, period_id, statement_id)
    return collection(list[StatementOut], db, select(st).where(service.scoped(st, p), st.c.series_id == item.series_id),
                      bounds, (st.c.revision_number,))


@router.get(R + "/audit-events", response_model=list[EventOut])
@router.get(P + "/audit-events", response_model=list[EventOut])
def history(period_id: UUID, access: Read, db: DB, bounds: Page, statement_id: UUID | None = None):
    if access[1] not in ("admin", "owner"):
        from app.services.business import Forbidden
        raise Forbidden
    p = period(db, access, period_id)
    query = select(events).where(service.scoped(events, p))
    if statement_id:
        service.fetch(db, p, statement_id)
        query = query.where(events.c.statement_id == statement_id)
    return collection(list[EventOut], db, query, bounds, (events.c.created_at, events.c.id))


@router.get(P + "/financial-ratios", response_model=Snapshot)
def ratios(period_id: UUID, access: Read, db: DB):
    return checked(Snapshot, analysis.snapshot(db, period(db, access, period_id), access[0].base_currency)[0])


@router.get(P + "/financial-ratios/{code}", response_model=Snapshot)
def ratio(period_id: UUID, code: str, access: Read, db: DB):
    result, _ = analysis.snapshot(db, period(db, access, period_id), access[0].base_currency)
    result["metrics"] = {code: service.required(result["metrics"].get(code))}
    return checked(Snapshot, result)


@router.get(P + "/financial-comparisons", response_model=Comparison)
def compare(period_id: UUID, previous_period_id: UUID, access: Read, db: DB):
    return checked(Comparison, analysis.compare(db, period(db, access, period_id),
                                     period(db, access, previous_period_id), access[0].base_currency))
