import os
import secrets
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url

from app.core.config import settings
from app.db.session import engine
from app.main import app


@pytest.fixture(scope="session")
def database():
    raw = os.getenv("TEST_DATABASE_URL")
    if not raw:
        pytest.skip("Run tests/run_postgres.py for PostgreSQL verification")
    url = make_url(raw)
    if (url.drivername != "postgresql+psycopg" or url.host != "127.0.0.1"
            or url.database != "afi_test" or url.query):
        pytest.fail("Expected a dedicated loopback afi_test maintenance database")
    admin = create_engine(url, isolation_level="AUTOCOMMIT")
    # Never reuse or downgrade the maintenance database. Only drop a database
    # after this process successfully created that exact random identifier.
    name = "afi_test_" + uuid4().hex
    with admin.connect() as conn:
        conn.execute(text(f"CREATE DATABASE {name}"))
    try:
        with pytest.MonkeyPatch.context() as patch:
            patch.setenv("DATABASE_URL", url.set(database=name).render_as_string(hide_password=False))
            patch.setenv("JWT_SECRET", secrets.token_urlsafe(48))
            settings.cache_clear()
            engine.cache_clear()
            try:
                with engine().connect() as conn:
                    assert conn.scalar(text("SELECT current_database()")) == name
                    conn.commit()
                    cfg = Config("alembic.ini")
                    cfg.attributes["connection"] = conn
                    command.upgrade(cfg, "0001")
                    conn.execute(text("""
                        INSERT INTO users(id,email,password_hash) VALUES (gen_random_uuid(),'legacy@example.com','disabled');
                        INSERT INTO businesses(id,name) VALUES (gen_random_uuid(),'Legacy');
                        INSERT INTO business_memberships(id,business_id,user_id,role)
                            SELECT gen_random_uuid(),b.id,u.id,'owner' FROM businesses b CROSS JOIN users u;
                        INSERT INTO financial_periods(id,business_id,name,start_date,end_date)
                            SELECT gen_random_uuid(),id,'Legacy','2024-01-01','2024-12-31' FROM businesses
                    """))
                    def baseline():
                        return [conn.execute(text(f"SELECT * FROM {table}")).all()
                                for table in ("users", "businesses", "business_memberships", "financial_periods")]
                    before = baseline()
                    conn.commit()
                    command.upgrade(cfg, "head")
                    assert baseline() == before
                    conn.commit()
                    command.downgrade(cfg, "0001")
                    assert baseline() == before
                    conn.commit()
                    command.upgrade(cfg, "head")
                    assert baseline() == before
                    conn.commit()
                    command.downgrade(cfg, "base")
                    assert set(inspect(conn).get_table_names()) <= {"alembic_version"}
                    conn.commit()
                    command.upgrade(cfg, "head")
                    command.check(cfg)
                # Direct SQL tests retain this handle even when a permissions test
                # switches the application's cached engine to a restricted login.
                original = engine()
                try:
                    yield original
                finally:
                    original.dispose()
            finally:
                engine().dispose()
                engine.cache_clear()
                settings.cache_clear()
    finally:
        with admin.connect() as conn:
            conn.execute(text(f"DROP DATABASE {name}"))
        admin.dispose()


@pytest.fixture
def client(database):
    with TestClient(app) as http:
        yield http
