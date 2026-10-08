import os
import sys
import time

from sqlalchemy import create_engine, text


def main() -> int:
    url = os.environ.get("DATABASE_URL")
    if not url:
        print("DATABASE_URL is not set", file=sys.stderr)
        return 2

    timeout = int(os.environ.get("DB_WAIT_TIMEOUT_SECONDS", "60"))
    interval = float(os.environ.get("DB_WAIT_INTERVAL_SECONDS", "1.5"))
    started = time.time()

    engine = create_engine(url, pool_pre_ping=True, future=True)
    attempt = 0
    while True:
        attempt += 1
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print(f"Database is reachable (attempt {attempt})")
            return 0
        except Exception as exc:
            elapsed = time.time() - started
            if elapsed >= timeout:
                print(f"Database not reachable after {timeout}s: {exc}", file=sys.stderr)
                return 1
            print(f"Waiting for DB (attempt {attempt}, {elapsed:.1f}s elapsed)")
            time.sleep(interval)


if __name__ == "__main__":
    sys.exit(main())
