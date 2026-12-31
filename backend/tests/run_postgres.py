"""Run the suite on a private temporary local cluster, never the configured server."""
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory


def main():
    with TemporaryDirectory(prefix="afi_pg_") as directory:
        data = str(Path(directory) / "data")
        password = secrets.token_urlsafe(32)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        pwfile = Path(directory) / "init.pw"
        pwfile.write_text(password, encoding="ascii")
        subprocess.run(
            ["initdb", "-D", data, "-U", "afi_runner", "--auth=scram-sha-256",
             f"--pwfile={pwfile}", "--encoding=UTF8", "--locale=C"],
            check=True, stdout=subprocess.DEVNULL,
        )
        pwfile.unlink()
        ctl = ["pg_ctl", "-D", data, "-w"]
        subprocess.run(ctl + ["-l", str(Path(directory) / "server.log"), "-o",
                              f"-h 127.0.0.1 -p {port}", "start"], check=True)
        try:
            env = dict(os.environ, PGPASSWORD=password)
            subprocess.run(["createdb", "-h", "127.0.0.1", "-p", str(port),
                            "-U", "afi_runner", "afi_test"], env=env, check=True)
            env.pop("PGPASSWORD")
            env["TEST_DATABASE_URL"] = (
                f"postgresql+psycopg://afi_runner:{password}@127.0.0.1:{port}/afi_test"
            )
            # Only the runner that just started this disposable cluster provisions roles.
            subprocess.run([sys.executable, "-B", "-m", "tests.rehearse", directory],
                           env=env, check=True)
            env["AFI_REHEARSAL"] = str(Path(directory) / "runtime.env")
            return subprocess.call([sys.executable, "-B", "-m", "pytest", "-p",
                                    "no:cacheprovider", "--assert=plain", "-q", "tests", *sys.argv[1:]], env=env)
        finally:
            subprocess.run(ctl + ["-m", "fast", "stop"], check=True)


if __name__ == "__main__":
    sys.exit(main())
