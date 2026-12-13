import os
from pathlib import Path

import psycopg

ROOT = Path(__file__).resolve().parents[2]

def get_connection():
    return psycopg.connect(
        host=os.getenv("PGHOST", "haproxy"),
        hostaddr=os.getenv("PGHOSTADDR", "10.0.11.10"),
        port=int(os.getenv("PGPORT", "5432")),
        dbname=os.getenv("PGDATABASE", "logi"),
        user=os.getenv("PGUSER", "logiapp"),
        password=os.environ["APP_PASSWORD"],
        sslmode="verify-full",
        sslrootcert=str(ROOT / "data/tls/ca/ca.crt"),
        connect_timeout=5
    )
