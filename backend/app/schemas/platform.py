from datetime import date, datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import (
    BaseModel, ConfigDict, EmailStr, Field, SecretStr, StringConstraints,
    field_validator, model_validator,
)

Role = Literal["owner", "admin", "analyst", "viewer"]
Currency = Literal["LKR", "USD", "EUR", "GBP", "INR"]
Name = Annotated[str, StringConstraints(
    strip_whitespace=True, min_length=1, max_length=150, pattern=r"^[^\x00]+$"
)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Email(Input):
    email: EmailStr

    @field_validator("email")
    @classmethod
    def normalize(cls, value):
        return value.lower()


class Credentials(Email):
    password: SecretStr = Field(min_length=15, max_length=128)


class Record(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    created_at: datetime


class UserOut(Record):
    email: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class BusinessCreate(Input):
    name: Name
    base_currency: Currency = "LKR"


class Patch(Input):
    @model_validator(mode="after")
    def require_changes(self):
        if not self.model_fields_set or None in self.model_dump(exclude_unset=True).values():
            raise ValueError("Supply at least one change without null fields")
        return self


class BusinessPatch(Patch):
    name: Name | None = None
    base_currency: Currency | None = None


class BusinessOut(Record):
    name: str
    base_currency: Currency
    updated_at: datetime


class MemberAdd(Email):
    role: Role


class MemberPatch(Input):
    role: Role


class MemberOut(Record):
    business_id: UUID
    user_id: UUID
    role: Role


class PeriodCreate(Input):
    name: Name
    start_date: date
    end_date: date


class PeriodPatch(Patch):
    name: Name | None = None
    start_date: date | None = None
    end_date: date | None = None


class PeriodOut(Record):
    business_id: UUID
    name: str
    start_date: date
    end_date: date
    status: Literal["open", "closed"]
    updated_at: datetime
