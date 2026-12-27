from app.db.models import Period
from app.db.repositories import Conflict, flush


class DateOrderError(Exception):
    pass


def save(db, business_id, data, period=None):
    if period is None:
        period = Period(business_id=business_id)
    elif period.status != "open":
        raise Conflict
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(period, field, value)
    if period.start_date > period.end_date:
        raise DateOrderError
    db.add(period)
    flush(db)
    return period


def close(db, period):
    if period.status != "open":
        raise Conflict
    period.status = "closed"
    flush(db)
    return period
