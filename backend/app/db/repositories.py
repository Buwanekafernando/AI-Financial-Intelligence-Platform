from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models import Membership, Period, User


class Conflict(Exception):
    pass


def flush(db: Session):
    try:
        db.flush()
    except IntegrityError as exc:
        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise Conflict from None
        raise


def by_email(db: Session, email: str):
    return db.scalar(select(User).where(User.email == email))


def scoped(db: Session, model: type[Membership] | type[Period], business_id: UUID, key: UUID):
    return db.scalar(select(model).filter_by(business_id=business_id, id=key))
