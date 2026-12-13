import argparse
import concurrent.futures
import collections
import threading
import requests
import statistics
import time

from datetime import datetime

parser = argparse.ArgumentParser()
parser.add_argument("--rate", type=int, default=50)
parser.add_argument("--duration", type=int, default=300)
parser.add_argument("--workers", type=int, default=32)
parser.add_argument("--prefix", default="T5-LOAD")
args = parser.parse_args()

URL = "http://127.0.0.1:8050/pedidos"

TOTAL = args.rate * args.duration

local = threading.local()

run_id = datetime.now().strftime("%Y%m%d%H%M%S")

prefix = f"{args.prefix}-{run_id}"


def create_order(i):

    if not hasattr(local, "session"):
        local.session = requests.Session()

    referencia = f"{prefix}-{i:06d}"

    payload = {
        "referencia": referencia,
        "cliente": "Cliente prueba carga",
        "monto": "150.00"
    }

    if i % 20 == 0:
        payload["simular_fallo"] = "SIN_CREDITO"

    elif i % 20 == 1:
        payload["simular_fallo"] = "SIN_VEHICULO"

    elif i % 20 == 2:
        payload["simular_fallo"] = "FALLO_CONFIRMACION"

    start = time.monotonic()

    try:

        response = local.session.post(
            URL,
            json=payload,
            timeout=30
        )

        return (
            response.status_code,
            time.monotonic() - start,
            referencia
        )

    except requests.RequestException:

        return (
            0,
            time.monotonic() - start,
            referencia
        )


print("===== PRUEBA DE CARGA LOGIANDES =====", flush=True)
print("INICIO:", datetime.now().astimezone(), flush=True)
print("PREFIJO:", prefix, flush=True)
print("TASA OBJETIVO:", args.rate, flush=True)
print("DURACION:", args.duration, flush=True)
print("PEDIDOS OBJETIVO:", TOTAL, flush=True)

futures = []

start = time.monotonic()

with concurrent.futures.ThreadPoolExecutor(
    max_workers=args.workers
) as executor:

    for i in range(TOTAL):

        target = start + i / args.rate
        delay = target - time.monotonic()

        if delay > 0:
            time.sleep(delay)

        futures.append(
            executor.submit(create_order, i)
        )

        if (i + 1) % args.rate == 0:

            completed = sum(f.done() for f in futures)

            print(
                f"PROGRAMADOS={i+1} "
                f"RESPUESTAS={completed} "
                f"EN_ESPERA={i+1-completed}",
                flush=True
            )

    results = [
        f.result()
        for f in concurrent.futures.as_completed(futures)
    ]

elapsed = time.monotonic() - start

statuses = collections.Counter(
    result[0] for result in results
)

accepted = statuses.get(201, 0)

latencies = sorted(
    result[1] for result in results
    if result[0] == 201
)

print("\n===== RESULTADOS =====")
print("PREFIJO:", prefix)
print("SOLICITUDES:", len(results))
print("ACEPTADAS:", accepted)
print("NO CONFIRMADAS POR HTTP:", TOTAL - accepted)
print("CODIGOS HTTP:", dict(statuses))
print("TIEMPO TOTAL:", round(elapsed, 2))
print("TASA EFECTIVA:", round(accepted / elapsed, 2))

if latencies:

    p95 = latencies[
        min(len(latencies)-1, int(len(latencies)*0.95))
    ]

    print("LATENCIA MEDIA:", round(
        statistics.mean(latencies)*1000, 2
    ), "ms")

    print("LATENCIA P95:", round(p95*1000, 2), "ms")

print("FIN:", datetime.now().astimezone())

for status, latency, reference in results:

    if status != 201:
        print("REVISAR:", reference, "HTTP:", status)

