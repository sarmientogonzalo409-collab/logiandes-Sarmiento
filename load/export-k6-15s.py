import csv
import json
import math

from pathlib import Path
from datetime import datetime
from collections import defaultdict

ROOT = Path("evidencias/tarea7")
INTERVAL = 15

def percentile(values, p):
    if not values:
        return ""

    values = sorted(values)
    index = (len(values) - 1) * p / 100
    low = math.floor(index)
    high = math.ceil(index)

    if low == high:
        return values[low]

    return (
        values[low] +
        (values[high] - values[low]) * (index - low)
    )

def new_bucket():
    return {
        "latency": [],
        "errors": [],
        "accepted": 0,
        "rejected": 0,
        "dropped": 0
    }

rows = []
report = []

for path in sorted(ROOT.glob("E717-*-metrics.json")):

    profile = path.name.replace(
        "E717-", ""
    ).replace("-metrics.json", "")

    buckets = defaultdict(new_bucket)

    with path.open(encoding="utf-8") as f:
        for line in f:

            point = json.loads(line)

            if point.get("type") != "Point":
                continue

            metric = point.get("metric")

            if metric not in {
                "pedidos_latency",
                "pedidos_error_rate",
                "pedidos_accepted",
                "pedidos_rejected",
                "dropped_iterations"
            }:
                continue

            data = point["data"]
            timestamp = datetime.fromisoformat(
                data["time"].replace("Z", "+00:00")
            ).timestamp()

            interval = int(timestamp // INTERVAL) * INTERVAL
            value = float(data["value"])
            bucket = buckets[interval]

            if metric == "pedidos_latency":
                bucket["latency"].append(value)

            elif metric == "pedidos_error_rate":
                bucket["errors"].append(value)

            elif metric == "pedidos_accepted":
                bucket["accepted"] += value

            elif metric == "pedidos_rejected":
                bucket["rejected"] += value

            elif metric == "dropped_iterations":
                bucket["dropped"] += value

    total_accepted = 0
    total_dropped = 0

    if not buckets:
        continue

    for timestamp in range(
        min(buckets), max(buckets) + INTERVAL, INTERVAL
    ):

        bucket = buckets[timestamp]
        latency = bucket["latency"]
        errors = bucket["errors"]

        p95 = percentile(latency, 95)

        rows.append([
            profile,
            datetime.fromtimestamp(
                timestamp
            ).astimezone().isoformat(),
            len(latency),
            round(sum(latency) / len(latency), 3)
                if latency else "",
            round(p95, 3) if latency else "",
            round(max(latency), 3) if latency else "",
            len(errors),
            round(sum(errors) / len(errors) * 100, 6)
                if errors else "",
            int(bucket["accepted"]),
            int(bucket["rejected"]),
            int(bucket["dropped"]),
            round(bucket["accepted"] / INTERVAL, 3)
        ])

        total_accepted += bucket["accepted"]
        total_dropped += bucket["dropped"]

    result = (
        f"{profile}: "
        f"intervalos={len(buckets)}, "
        f"aceptados={int(total_accepted)}, "
        f"descartados={int(total_dropped)}"
    )

    print(result)
    report.append(result)

output = ROOT / "E730-metricas-k6-15s.csv"

with output.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)

    writer.writerow([
        "perfil",
        "timestamp",
        "muestras_latencia",
        "latencia_promedio_ms",
        "latencia_p95_ms",
        "latencia_maxima_ms",
        "muestras_error",
        "tasa_error_porcentaje",
        "pedidos_aceptados",
        "pedidos_rechazados",
        "iteraciones_descartadas",
        "rps_aceptados"
    ])

    writer.writerows(rows)

report.append(f"TOTAL INTERVALOS: {len(rows)}")

(ROOT / "E730-resumen-exportacion-k6.txt").write_text(
    "\n".join(report) + "\n",
    encoding="utf-8"
)

print("\nTOTAL INTERVALOS:", len(rows))
print("ARCHIVO:", output)
