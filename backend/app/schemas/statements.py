from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.financial.accounts_v1 import ACCOUNTS
from app.schemas.platform import Input
from app.schemas.financial_schema import ResultNumber

Note = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500,
                                        pattern=r"^[^\x00]+$")]
Kind = Literal["income", "balance", "cash_flow"]


class Value(Input):
    state: Literal["reported", "not_applicable"] = "reported"
    amount: Decimal | None = Field(None, max_digits=20, decimal_places=4, allow_inf_nan=False)
    notes: Note | None = None
    source_label: Note | None = None

    @model_validator(mode="after")
    def consistency(self):
        if self.state == "reported" and self.amount is None:
            raise ValueError("Amount required")
        if self.state == "not_applicable" and (self.amount is not None or not self.notes):
            raise ValueError("Exclusions need a reason and no amount")
        return self


class Line(Value):
    code: str

    @model_validator(mode="after")
    def check_account(self):
        spec = ACCOUNTS.get(self.code)
        if not spec or (self.amount is None and not spec["allow_na"]):
            raise ValueError("Invalid account or prohibited exclusion")
        if self.amount is not None and self.amount < 0 and not spec["signed"]:
            raise ValueError("Negative magnitude")
        return self


class Create(Input):
    statement_type: Kind
    lines: list[Line] = Field(default_factory=list, max_length=100)
    notes: Note | None = None

    @model_validator(mode="after")
    def check_lines(self):
        if len({x.code for x in self.lines}) != len(self.lines):
            raise ValueError("Duplicate account")
        if any(ACCOUNTS[x.code]["statement_type"] != self.statement_type for x in self.lines):
            raise ValueError("Wrong account classification")
        return self


class Edit(Input):
    notes: Note


class Reason(Input):
    reason: Note


class Batch(Input):
    statement_ids: list[UUID] = Field(min_length=2, max_length=3)

    @model_validator(mode="after")
    def distinct(self):
        if len(set(self.statement_ids)) != len(self.statement_ids):
            raise ValueError("Duplicate revision")
        return self


# Decimal tokens are rendered directly by the router after output validation.


class Output(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class AccountOut(Output):
    id: UUID
    created_at: datetime
    code: str
    name: str
    statement_type: Kind
    category: str
    account_kind: str
    signed: bool
    required: bool
    allow_na: bool
    calculation_role: str
    taxonomy_version: str


class Scoped(Output):
    business_id: UUID
    period_id: UUID


class LineOut(Scoped):
    id: UUID
    statement_id: UUID
    statement_type: Kind
    account_definition_id: UUID
    code: str
    taxonomy_version: str
    state: Literal["reported", "not_applicable"]
    amount: ResultNumber | None
    notes: str | None
    source_label: str | None
    source_reference: dict | None
    created_at: datetime
    updated_at: datetime


class Finding(Output):
    validation_code: str
    severity: Literal["error", "warning"]
    account_references: list[str]
    expected_value: ResultNumber | None
    actual_value: ResultNumber | None
    difference: ResultNumber | None
    message: str


class SavedFinding(Finding, Scoped):
    id: UUID
    statement_id: UUID
    validation_run_id: UUID
    statement_version: int
    rule_version: str
    created_at: datetime | None = None


class StatementOut(Scoped):
    id: UUID
    statement_type: Kind
    series_id: UUID
    revision_number: int
    previous_revision_id: UUID | None
    previous_number: int
    version: int
    reporting_scope: str
    currency: str
    status: Literal["draft", "submitted", "approved", "superseded", "rejected"]
    source_type: str
    calculation_version: str
    taxonomy_version: str
    notes: str | None
    created_by: UUID
    submitted_by: UUID | None
    reviewed_by: UUID | None
    created_at: datetime
    updated_at: datetime
    submitted_at: datetime | None
    reviewed_at: datetime | None
    review_reason: str | None


class Detail(StatementOut):
    lines: list[LineOut]
    totals: dict[str, ResultNumber | None]
    component_findings: list[Finding]


class EventOut(Scoped):
    id: UUID
    created_at: datetime
    actor_id: UUID
    statement_id: UUID | None
    resource_type: str
    resource_id: UUID
    action: str
    previous_status: str | None
    new_status: str | None
    change_summary: dict
    reason: str | None


class Metric(Output):
    value: ResultNumber | None
    status: Literal["available", "undefined", "unavailable"]
    unit: str
    reason: str | None


class Snapshot(Scoped):
    currency: str
    frequency: str | None
    taxonomy_version: str
    calculation_version: str
    source_revisions: list[UUID]
    opening_revisions: list[UUID]
    baseline_revisions: list[UUID]
    metrics: dict[str, Metric]


class Comparison(Output):
    current: Snapshot
    previous: Snapshot
    changes: dict[str, dict[str, ResultNumber | str | None]]
    trends: dict[str, dict[str, ResultNumber | str | None]]
    reason: str | None = None
