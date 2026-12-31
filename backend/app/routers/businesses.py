from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select

from app.db.models import Business, Membership, Period
from app.db.repositories import by_email, flush, scoped
from app.db.session import DB
from app.routers.auth import Current, authorize
from app.schemas.platform import (
    BusinessCreate, BusinessOut, BusinessPatch, MemberAdd, MemberOut, MemberPatch,
    PeriodCreate, PeriodOut, PeriodPatch,
)
from app.services import business, periods
from app.db.schema_v1 import statements
from app.db.repositories import Conflict
from app.services.statements import audit

router = APIRouter(prefix="/api/v1/businesses", tags=["Businesses"])
Access = tuple[Business, str]
Read = Annotated[Access, Depends(authorize())]
Manage = Annotated[Access, Depends(authorize("owner", "admin", write=True))]
Edit = Annotated[Access, Depends(authorize("owner", "admin", "analyst", write=True))]


def page(offset: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=100)):
    return offset, limit


Page = Annotated[tuple[int, int], Depends(page)]


def listing(db, model, query, bounds):
    offset, limit = bounds
    return db.scalars(query.order_by(model.created_at, model.id).offset(offset).limit(limit)).all()


def resource(db, model, access, key):
    row = scoped(db, model, access[0].id, key)
    if row is None:
        raise HTTPException(404, "Resource not found")
    return row


@router.post("", response_model=BusinessOut, status_code=201)
def create_business(data: BusinessCreate, user: Current, db: DB):
    return business.create(db, data, user.id)


@router.get("", response_model=list[BusinessOut])
def list_businesses(user: Current, db: DB, bounds: Page):
    query = select(Business).join(Membership).where(Membership.user_id == user.id)
    return listing(db, Business, query, bounds)


@router.get("/{business_id}", response_model=BusinessOut)
def get_business(access: Read):
    return access[0]


@router.patch("/{business_id}", response_model=BusinessOut)
def update_business(data: BusinessPatch, access: Manage, db: DB):
    if data.base_currency and data.base_currency != access[0].base_currency and db.scalar(
        select(statements.c.id).filter_by(business_id=access[0].id).limit(1)
    ):
        raise Conflict
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(access[0], key, value)
    flush(db)
    return access[0]


@router.get("/{business_id}/members", response_model=list[MemberOut])
def members(access: Read, db: DB, bounds: Page):
    query = select(Membership).filter_by(business_id=access[0].id)
    return listing(db, Membership, query, bounds)


@router.post("/{business_id}/members", response_model=MemberOut, status_code=201)
def add_member(data: MemberAdd, access: Manage, db: DB):
    if data.role == "owner" and access[1] != "owner":
        raise business.Forbidden
    user = by_email(db, data.email)
    if not user or not user.active:
        raise HTTPException(404, "User unavailable")
    member = Membership(business_id=access[0].id, user_id=user.id)
    return business.change_role(db, access[1], member, data.role)


@router.patch("/{business_id}/members/{membership_id}", response_model=MemberOut)
def update_member(membership_id: UUID, data: MemberPatch, access: Manage, db: DB):
    member = resource(db, Membership, access, membership_id)
    return business.change_role(db, access[1], member, data.role)


@router.delete("/{business_id}/members/{membership_id}", status_code=204)
def remove_member(membership_id: UUID, access: Manage, db: DB):
    member = resource(db, Membership, access, membership_id)
    business.change_role(db, access[1], member, None)


@router.post("/{business_id}/periods", response_model=PeriodOut, status_code=201)
def create_period(data: PeriodCreate, access: Edit, db: DB):
    return periods.save(db, access[0].id, data)


@router.get("/{business_id}/periods", response_model=list[PeriodOut])
def list_periods(access: Read, db: DB, bounds: Page):
    query = select(Period).filter_by(business_id=access[0].id)
    return listing(db, Period, query, bounds)


@router.get("/{business_id}/periods/{period_id}", response_model=PeriodOut)
def get_period(period_id: UUID, access: Read, db: DB):
    return resource(db, Period, access, period_id)


@router.patch("/{business_id}/periods/{period_id}", response_model=PeriodOut)
def update_period(period_id: UUID, data: PeriodPatch, access: Edit, db: DB):
    return periods.save(db, access[0].id, data, resource(db, Period, access, period_id))


@router.post("/{business_id}/periods/{period_id}/close", response_model=PeriodOut)
def close_period(period_id: UUID, access: Manage, db: DB, user: Current):
    period = periods.close(db, resource(db, Period, access, period_id))
    audit(db, period, user, "period_closed", old="open")
    return period
