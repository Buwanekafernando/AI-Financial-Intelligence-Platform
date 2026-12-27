from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, WithJsonSchema, field_validator

from app.services.financial_service import MONEY_DIGITS, MONEY_PLACES

Money = Annotated[Decimal, Field(
    ge=0, max_digits=MONEY_DIGITS, decimal_places=MONEY_PLACES, allow_inf_nan=False
)]
ResultNumber = Annotated[Decimal, WithJsonSchema({"type": "number"}, mode="serialization")]


class IncomeStatementRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    revenue: Money
    cost_of_goods_sold: Money
    operating_expenses: Money
    interest_expense: Money
    taxes: Money

    @field_validator("*", mode="before")
    @classmethod
    def validate_amount(cls, value: object) -> object:
        if isinstance(value, bool) or not isinstance(value, (int, float, Decimal, str)):
            raise ValueError("Expected a monetary number or numeric string")
        return str(value)


class IncomeStatementResponse(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)

    gross_profit: ResultNumber
    operating_profit: ResultNumber
    net_profit: ResultNumber
    gross_profit_margin: ResultNumber | None
    operating_profit_margin: ResultNumber | None
    net_profit_margin: ResultNumber | None
