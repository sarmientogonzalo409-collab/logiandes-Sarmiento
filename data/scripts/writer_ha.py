import csv
import subprocess
import sys
import time
import re

run_id = sys.argv[1]
duration = int(sys.argv[2])

if not re.fullmatch(r"[A-Za-z0-9-]+", run_id):
    raise ValueError("Identificador no valido")

writer = csv.writer(sys.stdout)

writer.writerow([
    "sequence",
    "reference",
    "start_epoch",
    "end_epoch",
    "latency_ms",
    "status",
    "server",
    "error"
])

sys.stdout.flush()

deadline = time.monotonic() + duration
sequence = 0

while time.monotonic() < deadline:

    sequence += 1
    ref = f"{run_id}-{sequence:08d}"

    sql = (
        "INSERT INTO pedidos_conf(ref) "
        f"VALUES ('{ref}') "
        "RETURNING inet_server_addr();"
    )

    start_epoch = time.time()
    start = time.monotonic()

    try:
        result = subprocess.run(
            [
                "psql", "-X", "-q", "-A", "-t",
                "-v", "ON_ERROR_STOP=1",
                "-c", sql
            ],
            capture_output=True,
            text=True,
            timeout=5
        )

        status = "ACK" if result.returncode == 0 else "ERROR"
        server = result.stdout.strip() if status == "ACK" else ""
        error = result.stderr.strip()

    except subprocess.TimeoutExpired:
        status = "ERROR"
        server = ""
        error = "TIMEOUT"

    end_epoch = time.time()
    latency = (time.monotonic() - start) * 1000

    writer.writerow([
        sequence,
        ref,
        start_epoch,
        end_epoch,
        round(latency, 3),
        status,
        server,
        error.replace("\n", " ")
    ])

    sys.stdout.flush()
    time.sleep(0.2)
