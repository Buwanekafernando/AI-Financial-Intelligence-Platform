"""Frozen financial table definitions shared with migration 0002."""
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB
from app.db.models import Base

U = sa.Uuid
S = sa.String
I = sa.Integer


def col(name, dtype=S, **kw):
    return sa.Column(name, dtype, nullable=False, **kw)


def stamp(name):
    return col(name, sa.DateTime(timezone=True), server_default=sa.func.now())


def table(name, *items):
    return sa.Table(name, Base.metadata, col("id", U, primary_key=True),
                    stamp("created_at"), *items)


def fk(cols, target, keys):
    return sa.ForeignKeyConstraint(cols.split(), [target + "." + k for k in keys.split()],
                                   ondelete="RESTRICT")


def actor(name, optional=False):
    return sa.Column(name, U, sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=optional)


def tenant():
    return col("business_id", U), col("period_id", U), fk(
        "business_id period_id", "financial_periods", "business_id id"
    )


def child(optional=False):
    return (*tenant(), sa.Column("statement_id", U, nullable=optional),
            fk("business_id period_id statement_id", "financial_statements", "business_id period_id id"))


accounts = table(
    "account_definitions", col("code"), col("name"), col("statement_type"), col("category"),
    col("account_kind"), col("signed", sa.Boolean), col("required", sa.Boolean),
    col("allow_na", sa.Boolean), col("calculation_role"), col("taxonomy_version"),
    sa.UniqueConstraint("code", "taxonomy_version"),
    sa.UniqueConstraint("id", "statement_type", "taxonomy_version"),
)
identity = "business_id period_id statement_type currency reporting_scope".split()
lineage = identity + ["series_id"]
statements = table(
    "financial_statements", *tenant(), col("statement_type"), col("currency"),
    col("reporting_scope"), col("series_id", U), col("revision_number", I),
    sa.Column("previous_revision_id", U, unique=True),
    sa.Column("previous_number", I, sa.Computed("revision_number - 1", persisted=True)),
    col("version", I), col("status"), col("taxonomy_version"), col("calculation_version"),
    col("source_type"), sa.Column("notes", S), actor("created_by"), actor("submitted_by", True),
    actor("reviewed_by", True), sa.Column("submitted_at", sa.DateTime(timezone=True)),
    sa.Column("reviewed_at", sa.DateTime(timezone=True)), sa.Column("review_reason", S),
    stamp("updated_at"),
    sa.CheckConstraint("statement_type IN ('income','balance','cash_flow') AND reporting_scope='standalone'"),
    sa.CheckConstraint("status IN ('draft','submitted','rejected','approved','superseded')"),
    sa.CheckConstraint("revision_number > 0 AND version > 0 AND (revision_number=1)=(previous_revision_id IS NULL) "
                       "AND (revision_number<>1 OR series_id=id)"),
    sa.CheckConstraint("taxonomy_version='1' AND calculation_version='1' AND source_type='manual'"),
    sa.UniqueConstraint(*identity, "revision_number", name="uq_statement_revision"),
    sa.UniqueConstraint("business_id", "period_id", "id"),
    sa.UniqueConstraint("id", "statement_type", "taxonomy_version"),
    sa.UniqueConstraint(*lineage, "revision_number", "id", name="uq_revision_parent"),
    fk(" ".join(lineage + ["previous_number", "previous_revision_id"]), "financial_statements",
       " ".join(lineage + ["revision_number", "id"])),
)
for name, predicate in [("active", "status IN ('draft','submitted')"), ("approved", "status='approved'")]:
    sa.Index("uq_financial_" + name, *(statements.c[k] for k in identity), unique=True,
             postgresql_where=sa.text(predicate))

lines = table(
    "statement_line_items", *child(), col("statement_type"), col("taxonomy_version"),
    col("account_definition_id", U), col("state"), sa.Column("amount", sa.Numeric(20, 4)),
    sa.Column("source_label", S), sa.Column("source_reference", JSONB), sa.Column("notes", S),
    stamp("updated_at"),
    fk("statement_id statement_type taxonomy_version", "financial_statements", "id statement_type taxonomy_version"),
    fk("account_definition_id statement_type taxonomy_version", "account_definitions", "id statement_type taxonomy_version"),
    sa.UniqueConstraint("statement_id", "account_definition_id"),
    sa.CheckConstraint("(state='reported' AND amount IS NOT NULL AND amount <> 'NaN'::numeric) OR "
                       "(state='not_applicable' AND amount IS NULL AND length(trim(coalesce(notes,'')))>0)"),
)
findings = table(
    "statement_validation_results", *child(), col("validation_run_id", U), col("statement_version", I),
    col("validation_code"), col("severity"), col("account_references", JSONB),
    *(sa.Column(k, sa.Numeric(24, 4)) for k in ("expected_value", "actual_value", "difference")),
    col("message"), col("rule_version"), sa.CheckConstraint("severity IN ('warning','error')"),
)
events = table(
    "financial_audit_events", *child(True), actor("actor_id"), col("action"), col("resource_type"),
    col("resource_id", U), sa.Column("previous_status", S), sa.Column("new_status", S),
    col("change_summary", JSONB), sa.Column("reason", S),
)
for t in (findings, events):
    sa.Index("ix_" + t.name + "_history", t.c.business_id, t.c.period_id, t.c.statement_id, t.c.created_at)

TABLES = [accounts, statements, lines, findings, events]
