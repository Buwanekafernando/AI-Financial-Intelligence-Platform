from alembic import context

from app.core.config import DatabaseSettings
from app.db.models import Base
from app.db import schema_v1  # register financial tables
from app.db.session import connect


def migrate(connection):
    context.configure(connection=connection, target_metadata=Base.metadata, compare_server_default=True)
    with context.begin_transaction():
        context.run_migrations()


external = context.config.attributes.get("connection")
if external is not None:
    migrate(external)
else:
    with connect(DatabaseSettings()).connect() as connection:
        migrate(connection)
