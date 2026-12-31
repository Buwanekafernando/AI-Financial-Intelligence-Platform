from datetime import date, datetime
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Record:
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Mutable(Record):
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class User(Mutable, Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("email = lower(btrim(email)) AND length(email) BETWEEN 3 AND 254"),
    )
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    active: Mapped[bool] = mapped_column(server_default="true")


class Business(Mutable, Base):
    __tablename__ = "businesses"
    __table_args__ = (
        CheckConstraint("length(btrim(name)) BETWEEN 1 AND 150"),
        CheckConstraint("base_currency IN ('LKR','USD','EUR','GBP','INR')"),
    )
    name: Mapped[str]
    base_currency: Mapped[str] = mapped_column(server_default="LKR")


class Membership(Record, Base):
    __tablename__ = "business_memberships"
    __table_args__ = (
        UniqueConstraint("business_id", "user_id"),
        CheckConstraint("role IN ('owner','admin','analyst','viewer')"),
    )
    business_id: Mapped[UUID] = mapped_column(ForeignKey("businesses.id", ondelete="RESTRICT"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), index=True)
    role: Mapped[str]


class Period(Mutable, Base):
    __tablename__ = "financial_periods"
    __table_args__ = (
        UniqueConstraint("business_id", "start_date", "end_date"),
        UniqueConstraint("business_id", "id", name="uq_period_tenant"),
        CheckConstraint("length(btrim(name)) BETWEEN 1 AND 150"),
        CheckConstraint("start_date <= end_date"),
        CheckConstraint("status IN ('open','closed')"),
    )
    business_id: Mapped[UUID] = mapped_column(ForeignKey("businesses.id", ondelete="RESTRICT"))
    name: Mapped[str]
    start_date: Mapped[date]
    end_date: Mapped[date]
    status: Mapped[str] = mapped_column(server_default="open")
