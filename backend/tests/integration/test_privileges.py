import os
from uuid import UUID, uuid4

from dotenv import dotenv_values
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import DBAPIError

from app.core.config import settings
from app.db.session import engine
from app.main import app
from tests.integration.test_reporting import create_period, draft, approve, tenant


@pytest.fixture
def restricted(database, monkeypatch):
    file = os.getenv("AFI_REHEARSAL")
    if not file:
        pytest.skip("Requires tests/run_postgres.py")
    env = dotenv_values(file)
    url = make_url(env["DATABASE_URL"])
    assert url.host == "127.0.0.1" and url.port == database.url.port and url.port != 5432
    assert url.username == "afi_app" and url.database == "afi_dev"
    for key in ("DATABASE_URL", "JWT_SECRET"):
        monkeypatch.setenv(key, env[key])
    database.dispose()
    settings.cache_clear()
    engine.cache_clear()
    try:
        with TestClient(app) as client:
            yield client, engine()
    finally:
        engine().dispose()
        engine.cache_clear()
        settings.cache_clear()


def test_runtime_protections(restricted):
    client, db = restricted
    _, h, root, _ = tenant(client)
    p = create_period(client,h,root)
    url = approve(client,h,draft(client,h,p))
    current = client.get(url,headers=h).json()
    actor = current["created_by"]
    with db.connect() as conn:
        assert conn.scalar(text("SELECT current_user")) == "afi_app"
    def denied(sql, state):
        with pytest.raises(DBAPIError) as error, db.begin() as conn:
            conn.execute(text("SELECT set_config('afi.actor', :actor, true)"),dict(actor=actor))
            conn.execute(text(sql), dict(key=UUID(current["id"])))
        assert error.value.orig.sqlstate == state
    for sql in [
        "CREATE TABLE denied(id uuid)", "ALTER TABLE users ADD COLUMN denied int",
        "DELETE FROM users", "DELETE FROM businesses", "DELETE FROM financial_statements",
        "UPDATE account_definitions SET name='tamper'", "DELETE FROM account_definitions",
        "DELETE FROM financial_audit_events", "UPDATE financial_audit_events SET reason='tamper'",
        "SET ROLE afi_owner", "SET ROLE afi_migrator", "TRUNCATE statement_line_items",
        "CREATE TEMP TABLE denied(id uuid)",
    ]:
        denied(sql, "42501")
    for sql in [
        "UPDATE financial_statements SET notes='tamper',version=version+1 WHERE id=:key",
        "UPDATE financial_statements SET status='draft',version=version+1 WHERE id=:key",
        "UPDATE statement_line_items SET amount=42 WHERE statement_id=:key",
        "DELETE FROM statement_line_items WHERE statement_id=:key",
    ]:
        denied(sql,"P0001")
    successor = client.post(url+"/revisions",headers=h).json()
    approve(client,h,p+"/statements/"+successor["id"])
    denied("UPDATE statement_line_items SET amount=42 WHERE statement_id=:key","P0001")
    assert client.get(url,headers=h).json()["status"] == "superseded"
    # Direct SQL as an authenticated owner still cannot skip or fork lineage.
    current = successor
    template = """INSERT INTO financial_statements
        (id, business_id, period_id, statement_type, currency, reporting_scope, series_id,
         revision_number, previous_revision_id, version, status, taxonomy_version,
         calculation_version, source_type, created_by)
        SELECT gen_random_uuid(),business_id,period_id,{kind},currency,reporting_scope,{series},
               {number},id,1,'draft','1','1','manual',created_by
        FROM financial_statements WHERE id=:key"""
    denied(template.format(kind="statement_type",series="series_id",number=4),"23503")
    denied(template.format(kind="'balance'",series="series_id",number=3),"23503")
    denied(template.format(kind="statement_type",series="gen_random_uuid()",number=3),"23503")
    denied("UPDATE financial_statements SET calculation_version='2',version=version+1 WHERE id=:key","P0001")
    denied("UPDATE financial_statements SET taxonomy_version='2',version=version+1 WHERE id=:key","P0001")
