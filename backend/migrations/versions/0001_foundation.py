"""Initial identity, membership and reporting tables."""
import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None


def stamp(name):
    return sa.Column(name, sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now())


def identity():
    return sa.Column("id", sa.Uuid(), primary_key=True), stamp("created_at")


def reference(name, parent):
    return sa.Column(name, sa.Uuid(), sa.ForeignKey(parent + ".id", ondelete="RESTRICT"), nullable=False)


def label():
    return (
        sa.Column("name", sa.String(), nullable=False),
        sa.CheckConstraint("length(btrim(name)) BETWEEN 1 AND 150"),
    )


def upgrade():
    op.create_table(
        "users", *identity(), stamp("updated_at"),
        sa.Column("email", sa.String(), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False, server_default="true"),
        sa.CheckConstraint("email = lower(btrim(email)) AND length(email) BETWEEN 3 AND 254"),
    )
    op.create_table(
        "businesses", *identity(), stamp("updated_at"), *label(),
        sa.Column("base_currency", sa.String(), nullable=False, server_default="LKR"),
        sa.CheckConstraint("base_currency IN ('LKR','USD','EUR','GBP','INR')"),
    )
    op.create_table(
        "business_memberships", *identity(),
        reference("business_id", "businesses"), reference("user_id", "users"),
        sa.Column("role", sa.String(), nullable=False),
        sa.UniqueConstraint("business_id", "user_id"),
        sa.CheckConstraint("role IN ('owner','admin','analyst','viewer')"),
    )
    op.create_index("ix_business_memberships_user_id", "business_memberships", ["user_id"])
    op.create_table(
        "financial_periods", *identity(), stamp("updated_at"), *label(),
        reference("business_id", "businesses"),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.Column("status", sa.String(), nullable=False, server_default="open"),
        sa.UniqueConstraint("business_id", "start_date", "end_date"),
        sa.CheckConstraint("start_date <= end_date"),
        sa.CheckConstraint("status IN ('open','closed')"),
    )


def downgrade():
    for table in ("financial_periods", "business_memberships", "businesses", "users"):
        op.drop_table(table)
