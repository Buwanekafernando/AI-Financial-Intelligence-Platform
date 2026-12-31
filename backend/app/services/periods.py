from app.db.models import Period
from app.db.repositories import Conflict, flush
from app.db.schema_v1 import statements
from sqlalchemy import select


class DateOrderError(Exception):
    pass


def save(db, business_id, data, period=None):
    if period is None:
        period = Period(business_id=business_id)
    elif period.status != "open":
        raise Conflict
    elif any(getattr(data, k) != getattr(period, k) for k in data.model_fields_set
             if k in ("start_date", "end_date")) and db.scalar(
        select(statements.c.id).filter_by(business_id=business_id, period_id=period.id).limit(1)
    ):
        raise Conflict
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(period, field, value)
    if period.start_date > period.end_date:
        raise DateOrderError
    db.add(period)
    flush(db)
    return period


def close(db, period):
    if db.scalar(select(statements.c.id).filter_by(
        business_id=period.business_id, period_id=period.id
    ).where(statements.c.status.in_(["draft", "submitted"])).limit(1)):
        raise Conflict
    if period.status != "open":
        raise Conflict
    period.status = "closed"
    flush(db)
    return period
