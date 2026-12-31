"""Invoked only after the test runner starts its private local server."""
import os
from pathlib import Path
import secrets
import sys

import psycopg
from sqlalchemy.engine import make_url

from provision_dev import migrate, provision


def run(directory):
    url = make_url(os.environ["TEST_DATABASE_URL"])
    if url.host != "127.0.0.1" or url.port in (5432, None) or url.username != "afi_runner":
        raise ValueError("Not a disposable cluster")
    with psycopg.connect(dbname="afi_test", user="afi_runner", password=url.password,
                         host=url.host, port=url.port) as conn:
        if not (directory / "data").samefile(conn.execute("SHOW data_directory").fetchone()[0]):
            raise ValueError("Cluster directory mismatch")
    secret = secrets.token_urlsafe(48)
    provision(url.password, secret, directory / "runtime.env", url.port, url.username)
    migrate(url.port, secret, "0002")
    print("Isolated restricted-role migration rehearsal complete")


if __name__ == "__main__":
    try:
        run(Path(sys.argv[1]))
    except Exception as exc:
        sys.exit(f"Rehearsal failed: {type(exc).__name__}, SQLSTATE {getattr(exc, 'sqlstate', None)}")
