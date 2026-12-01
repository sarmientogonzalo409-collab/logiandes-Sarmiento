#!/usr/bin/env python3

import csv
import os
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor

URL = os.environ["LOGIANDES_URL"]
TOTAL = 240
FILE = "evidencias/52_Monitoreo_HA.csv"
os.makedirs("evidencias", exist_ok=True)

def probe(i):
    timestamp = datetime.now(timezone.utc).isoformat()
    start = time.monotonic()
    node = "-"
    code = 0

    try:
        with urllib.request.urlopen(URL, timeout=3) as response:
            code = response.status
            node = response.read().decode().strip()
    except urllib.error.HTTPError as error:
        code = error.code
    except Exception:
        pass

    latency = round((time.monotonic() - start) * 1000, 2)
    status = "OK" if code == 200 else "FAIL"

    return [i, timestamp, code, node, latency, status]

with ThreadPoolExecutor(max_workers=5) as pool:
    with open(FILE, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            "solicitud", "timestamp_utc", "http",
            "servidor", "latencia_ms", "estado"
        ])

        start = time.monotonic()
        futures = []

        for i in range(1, TOTAL + 1):
            time.sleep(max(0, start + i - 1 - time.monotonic()))
            futures.append(pool.submit(probe, i))

            while futures and futures[0].done():
                row = futures.pop(0).result()
                writer.writerow(row)
                file.flush()
                print(*row, sep=" | ", flush=True)

        for future in futures:
            row = future.result()
            writer.writerow(row)
            file.flush()
            print(*row, sep=" | ", flush=True)

print("Monitoreo finalizado")
