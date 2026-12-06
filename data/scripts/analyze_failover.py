#!/usr/bin/env python3

import csv
import math
import sys
from pathlib import Path
from datetime import datetime, timezone

out = Path(sys.argv[1])

failure = float(
    (out / "failure_epoch.txt").read_text().strip()
)

kill_completed = float(
    (out / "kill_completed_epoch.txt").read_text().strip()
)

old_node = (out / "old_primary.txt").read_text().strip()

old_ip = {
    "pg1": "10.0.21.11",
    "pg2": "10.0.21.12",
    "pg3": "10.0.21.13"
}[old_node]

new_ip = (
    (out / "new_primary.txt")
    .read_text().strip().split("|")[0]
)

with (out / "writer.csv").open() as f:
    rows = list(csv.DictReader(f))

surviving = {
    r.strip()
    for r in (out / "surviving_refs.txt").read_text().splitlines()
    if r.strip()
}

acks = [r for r in rows if r["status"] == "ACK"]

errors = [r for r in rows if r["status"] == "ERROR"]

pre_failure = [
    r for r in acks
    if float(r["end_epoch"]) <= failure
    and r["server"] == old_ip
]

post_failure = [
    r for r in acks
    if float(r["end_epoch"]) >= failure
    and r["server"] == new_ip
]

during_failure = [
    r for r in acks
    if failure < float(r["end_epoch"]) <= kill_completed
    and r["server"] == old_ip
]

unclassified = [
    r for r in acks
    if r not in pre_failure
    and r not in during_failure
    and r not in post_failure
]

lost = [
    r for r in acks
    if r["reference"] not in surviving
]

lost_before = [
    r for r in pre_failure
    if r["reference"] not in surviving
]

unconfirmed_but_present = [
    r for r in errors
    if r["reference"] in surviving
]

def percentile95(records):
    values = sorted(
        float(r["latency_ms"]) for r in records
    )
    if not values:
        return "NO DISPONIBLE"
    return round(values[math.ceil(len(values)*0.95)-1], 3)

def iso_time(value):
    return datetime.fromtimestamp(
        value, timezone.utc
    ).isoformat()

print("===== RESULTADOS DEL EXPERIMENTO =====")
print("Experimento:", out.name)
print("Antiguo primario:", old_node, old_ip)
print("Nuevo primario:", new_ip)
print("Inicio del fallo UTC:", iso_time(failure))
print("SIGKILL completado UTC:", iso_time(kill_completed))

print()
print("===== TRANSACCIONES =====")
print("Intentos totales:", len(rows))
print("Confirmadas ACK:", len(acks))
print("Intentos con error:", len(errors))
print("Pedidos encontrados:", len(surviving))
print("ACK antes del fallo:", len(pre_failure))
print("ACK durante el fallo:", len(during_failure))
print("ACK nuevo primario:", len(post_failure))
print("ACK sin clasificar:", len(unclassified))
print("ACK perdidos totales:", len(lost))
print("ACK perdidos antes del fallo:", len(lost_before))
print("Errores con pedido existente:", len(unconfirmed_but_present))

print()
print("===== LATENCIAS =====")
print("p95 total (ms):", percentile95(acks))
print("p95 antes del fallo (ms):", percentile95(pre_failure))
print("p95 despues del fallo (ms):", percentile95(post_failure))

print()
print("===== RTO =====")

if post_failure:
    first = min(
        post_failure,
        key=lambda r: float(r["end_epoch"])
    )

    first_time = float(first["end_epoch"])
    rto = first_time - failure

    print("Primera escritura recuperada:", first["reference"])
    print("Hora UTC:", iso_time(first_time))
    print("RTO segundos:", round(rto, 3))
    print("RTO minutos:", round(rto / 60, 4))
    print("Objetivo RTO <= 1800s:",
          "CUMPLE" if rto <= 1800 else "NO CUMPLE")
else:
    print("RTO: NO DETERMINADO")

print()
print("===== RPO OBSERVADO =====")

if not pre_failure:
    print("RPO: NO DETERMINADO")

elif not lost_before:
    print("RPO observado (segundos): 0")
    print("No se perdieron ACK previos al fallo")
    print("Objetivo RPO <= 60s: CUMPLE")

else:
    oldest = min(
        float(r["end_epoch"]) for r in lost_before
    )
    rpo = max(0, failure - oldest)

    print("Ventana de perdida observada (s):", round(rpo, 3))
    print("Objetivo RPO <= 60s:",
          "CUMPLE" if rpo <= 60 else "NO CUMPLE")

print()
print("===== REFERENCIAS ACK PERDIDAS =====")

for r in lost:
    print(r["reference"])

print("===== FIN DEL ANALISIS =====")
