"""Run from a local console. No migration credential is stored or exported."""
from getpass import getpass, GetPassWarning
import os
from pathlib import Path
import sys
import warnings

from provision_dev import migrate


if __name__ == "__main__":
    os.chdir(Path(__file__).resolve().parent)
    warnings.simplefilter("error", GetPassWarning)
    if not sys.stdin.isatty() or not sys.stderr.isatty() or any(
        os.getenv(key) for key in ("PGSERVICE", "PGHOSTADDR", "PGOPTIONS")
    ):
        sys.exit("Use an interactive console with no PostgreSQL connection overrides.")
    try:
        password = getpass("Local afi_migrator password: ")
        if not password:
            sys.exit("No password supplied.")
        migrate(5432, password, "0002")
    except Exception as exc:
        sys.exit(f"Upgrade stopped: {type(exc).__name__}, SQLSTATE {getattr(exc, 'sqlstate', None)}")
    print("afi_dev upgraded to 0002. Schema comparison passed.")
