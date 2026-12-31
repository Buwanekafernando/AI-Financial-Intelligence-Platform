"""Interactive, create-only provisioning for local PostgreSQL 18."""
import getpass
import os
from pathlib import Path
import secrets
import subprocess
import sys
import warnings

import psycopg
from alembic import command
from alembic.config import Config
from sqlalchemy import URL, create_engine


class Conflict(Exception):
    pass


def check_names(conn, env):
    if os.path.lexists(env) or conn.execute("""
        SELECT EXISTS (SELECT FROM pg_database WHERE datname = 'afi_dev')
            OR EXISTS (SELECT FROM pg_roles WHERE rolname IN
                ('afi_owner','afi_app','afi_migrator'))
    """).fetchone()[0]:
        raise Conflict


def migrate(port, password, revision):
    url = URL.create("postgresql+psycopg", username="afi_migrator", password=password,
                     host="127.0.0.1", port=port, database="afi_dev")
    engine = create_engine(url, hide_parameters=True)
    try:
        with engine.begin() as conn:
            conn.exec_driver_sql("SET LOCAL ROLE afi_owner")
            if revision == "0002":
                if conn.exec_driver_sql("SELECT version_num FROM alembic_version").scalar_one() != "0001":
                    raise Conflict
            config = Config("alembic.ini")
            config.attributes["connection"] = conn
            command.upgrade(config, revision)
            conn.exec_driver_sql("""
                GRANT SELECT, INSERT, UPDATE ON users, businesses, financial_periods,
                    business_memberships TO afi_app;
                GRANT DELETE ON business_memberships TO afi_app
            """)
            if revision == "0002":
                conn.exec_driver_sql("""
                    GRANT SELECT ON account_definitions TO afi_app;
                    GRANT SELECT, INSERT, UPDATE ON financial_statements TO afi_app;
                    GRANT SELECT, INSERT, UPDATE, DELETE ON statement_line_items TO afi_app;
                    GRANT SELECT, INSERT ON financial_audit_events, statement_validation_results TO afi_app
                """)
                command.check(config)
    finally:
        engine.dispose()


def provision(admin, migrator, env, port=5432, username="postgres"):
    local = dict(host="127.0.0.1", port=port, connect_timeout=5)
    privileged = dict(**local, user=username, password=admin, autocommit=True)
    app_password = secrets.token_urlsafe(48)
    with psycopg.connect(dbname="postgres", **privileged) as conn:
        check_names(conn, env)
        with conn.transaction():
            conn.execute("CREATE ROLE afi_owner NOLOGIN")
            conn.execute("CREATE ROLE afi_migrator NOLOGIN NOINHERIT")
            conn.execute("CREATE ROLE afi_app NOLOGIN NOINHERIT")
            conn.execute("GRANT afi_owner TO afi_migrator WITH INHERIT FALSE, SET TRUE")
            conn.execute("SET LOCAL password_encryption = 'scram-sha-256'")
            conn.pgconn.change_password(b"afi_migrator", migrator.encode())
            conn.pgconn.change_password(b"afi_app", app_password.encode())
        # CREATE DATABASE cannot participate in a transaction. Never drop or reuse
        # preexisting objects on failure, even if provisioning is interrupted.
        conn.execute("CREATE DATABASE afi_dev OWNER afi_owner TEMPLATE template0 ENCODING 'UTF8'")
        conn.execute("REVOKE ALL ON DATABASE afi_dev FROM PUBLIC")
        conn.execute("GRANT CONNECT ON DATABASE afi_dev TO afi_app, afi_migrator")
    with psycopg.connect(dbname="afi_dev", **privileged) as conn, conn.transaction():
        conn.execute("REVOKE ALL ON SCHEMA public FROM PUBLIC")
        conn.execute("GRANT USAGE, CREATE ON SCHEMA public TO afi_owner")
        conn.execute("GRANT USAGE ON SCHEMA public TO afi_app")
        conn.execute("ALTER DEFAULT PRIVILEGES FOR ROLE afi_owner REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC")
        conn.execute("ALTER ROLE afi_migrator LOGIN")
        conn.execute("ALTER ROLE afi_app LOGIN")
    migrate(port, migrator, "0001")
    with psycopg.connect(**local, dbname="afi_dev", user="afi_app", password=app_password) as conn:
        conn.execute("SELECT id FROM public.users LIMIT 0")
        if conn.execute("""
            SELECT has_schema_privilege('public','CREATE')
                OR has_database_privilege(current_database(),'CREATE')
                OR pg_has_role('afi_owner','SET') OR pg_has_role('afi_migrator','SET')
                OR has_table_privilege('users','DELETE')
        """).fetchone()[0]:
            raise RuntimeError("Unexpected application grants")
    with env.open("x", encoding="utf-8") as output:
        if os.name == "nt":
            identity = subprocess.check_output(["whoami"], text=True).strip()
            subprocess.run(["icacls", str(env), "/inheritance:r", "/grant:r", identity + ":F"],
                           check=True, capture_output=True)
        else:
            os.fchmod(output.fileno(), 0o600)
        output.write(f"DATABASE_URL=postgresql+psycopg://afi_app:{app_password}@127.0.0.1:{port}/afi_dev\n")
        output.write(f"JWT_SECRET={secrets.token_urlsafe(48)}\n")


def main():
    os.chdir(Path(__file__).resolve().parent)
    if not sys.stdin.isatty() or not sys.stderr.isatty():
        sys.exit("Run in an interactive local terminal.")
    warnings.simplefilter("error", getpass.GetPassWarning)
    if os.path.lexists(".env") or any(os.getenv(k) for k in
            ("DATABASE_URL", "JWT_SECRET", "MIGRATION_DATABASE_URL", "PGSERVICE", "PGHOSTADDR")):
        sys.exit("Local configuration conflict. Stopped before database changes.")
    admin = getpass.getpass("Existing local PostgreSQL administrator password: ")
    password = getpass.getpass("New unique migration password from your password manager: ")
    if (not admin or len(password) < 24 or password == admin or
            password != getpass.getpass("Repeat new migration password: ")):
        sys.exit("Invalid or mismatched passwords. No changes made.")
    provision(admin, password, Path(".env"))
    print("Provisioned afi_dev at 0001. Restricted application connection verified.")


if __name__ == "__main__":
    try:
        main()
    except Conflict:
        sys.exit("Existing role, database or configuration detected. No changes made.")
    except Exception as exc:
        # Never dump SQL, connection parameters, password verifiers or environment.
        sys.exit(f"Stopped ({type(exc).__name__}, SQLSTATE {getattr(exc, 'sqlstate', None)}). "
                 "Partial provisioning possible. Do not retry until reviewed.")
