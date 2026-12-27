from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models import Business, Membership
from app.db.repositories import Conflict, flush


class Forbidden(Exception):
    pass


def create(db: Session, data, user_id):
    business = Business(**data.model_dump())
    db.add(business)
    flush(db)
    db.add(Membership(business_id=business.id, user_id=user_id, role="owner"))
    flush(db)
    return business


def change_role(db: Session, actor: str, member: Membership, role: str | None):
    if actor != "owner" and "owner" in (member.role, role):
        raise Forbidden
    if member.role == "owner" and role != "owner":
        # The authorization dependency holds the business row lock until commit.
        owners = db.scalar(select(func.count()).select_from(Membership).filter_by(
            business_id=member.business_id, role="owner"
        ))
        if owners <= 1:
            raise Conflict
    if role is None:
        db.delete(member)
    else:
        member.role = role
        db.add(member)
    flush(db)
    return member
