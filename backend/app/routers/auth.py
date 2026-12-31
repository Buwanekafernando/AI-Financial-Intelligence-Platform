from typing import Annotated
from uuid import UUID

import jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select, text

from app.core.security import hasher, issue, subject, verify
from app.db.models import Business, Membership, User
from app.db.repositories import by_email, flush
from app.db.session import DB
from app.schemas.platform import Credentials, Token, UserOut

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


def unauthorized():
    return HTTPException(401, "Authentication failed", headers={"WWW-Authenticate": "Bearer"})


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: Credentials, db: DB):
    user = User(email=data.email, password_hash=hasher.hash(data.password.get_secret_value()))
    db.add(user)
    flush(db)
    return user


@router.post("/login", response_model=Token)
def login(data: Credentials, db: DB):
    user = by_email(db, data.email)
    valid = verify(user.password_hash if user else None, data.password.get_secret_value())
    if not valid or user is None or not user.active:
        raise unauthorized()
    return Token(access_token=issue(user.id))


def current_user(
    db: DB, credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))]
):
    if not credentials:
        raise unauthorized()
    try:
        key = subject(credentials.credentials)
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise unauthorized() from None
    user = db.get(User, key)
    if not user or not user.active:
        raise unauthorized()
    return user


Current = Annotated[User, Depends(current_user)]


@router.get("/me", response_model=UserOut)
def me(user: Current):
    return user


def authorize(*roles: str, write: bool = False):
    def check(business_id: UUID, user: Current, db: DB):
        query = select(Business).join(Membership).where(
            Business.id == business_id, Membership.user_id == user.id
        )
        # Serialize writes per tenant, then read current privileges after acquiring the lock.
        business = db.scalar(query.with_for_update(of=Business, read=not write))
        if not business:
            raise HTTPException(404, "Resource not found")
        role = db.scalar(select(Membership.role).filter_by(business_id=business_id, user_id=user.id))
        if not role:
            raise HTTPException(404, "Resource not found")
        if roles and role not in roles:
            raise HTTPException(403, "Insufficient permissions")
        if write:
            db.execute(text("SELECT set_config('afi.actor', :actor, true)"), {"actor": str(user.id)})
        return business, role

    return check
