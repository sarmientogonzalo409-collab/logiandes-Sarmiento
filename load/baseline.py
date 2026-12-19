import time
import uuid
import math
import requests

from collections import Counter
from pathlib import Path

BASE = "https://api.logiandes.local:8443"
CA = "security/tls/gateway/ca.crt"

DURATION = 180
RPS = 2

session = requests.Session()
session.verify = CA

secret = Path(
    "security/keycloak/secrets/integraciones.secret"
).read_text().strip()

def authenticate():
    response = session.post(
        BASE + "/realms/logiandes/protocol/openid-connect/token",
        data={
            "grant_type": "client_credentials",
            "client_id": "integraciones",
            "client_secret": secret
        },
        timeout=15
    )

    response.raise_for_status()
    data = response.json()

    session.headers["Authorization"] = (
        "Bearer " + data["access_token"]
    )

    return time.monotonic() + max(
        1, data.get("expires_in", 60) - 10
    )

token_expiry = authenticate()

prefix = "T7-BASE-" + uuid.uuid4().hex[:8]

print("=== CARGA MODERADA LOGIANDES ===", flush=True)
print("PREFIJO:", prefix, flush=True)
print("DURACION:", DURATION, flush=True)
print("RPS OBJETIVO:", RPS, flush=True)

latencies = []
statuses = Counter()

total = 0
success = 0
errors = 0

start = time.monotonic()

while time.monotonic() - start < DURATION:

    if time.monotonic() >= token_expiry:
        token_expiry = authenticate()

    iteration_start = time.monotonic()
    total += 1

    payload = {
        "referencia": f"{prefix}-{total}",
        "cliente": "Prueba dimensionamiento Tarea 7",
        "monto": "150.00",
        "simular_fallo": None
    }

    request_start = time.monotonic()

    try:
        response = session.post(
            BASE + "/api/pedidos",
            json=payload,
            timeout=10
        )

        statuses[str(response.status_code)] += 1

        if response.status_code == 201:
            success += 1
        else:
            errors += 1
            print("HTTP ERROR:", response.status_code,
                  flush=True)

    except requests.RequestException as exc:
        errors += 1
        statuses["connection_error"] += 1
        print("ERROR:", type(exc).__name__, flush=True)

    latencies.append(
        (time.monotonic() - request_start) * 1000
    )

    if total % 20 == 0:
        print(
            f"Enviados={total} "
            f"Exitosos={success} Errores={errors}",
            flush=True
        )

    elapsed = time.monotonic() - iteration_start
    time.sleep(max(0, (1 / RPS) - elapsed))

duration = time.monotonic() - start

ordered = sorted(latencies)
p95 = ordered[math.ceil(len(ordered) * 0.95) - 1]

print("\n=== RESULTADOS ===")
print("SOLICITUDES:", total)
print("EXITOSAS:", success)
print("ERRORES:", errors)
print("CODIGOS HTTP:", dict(statuses))
print("TASA ERROR:", round(errors / total * 100, 3), "%")
print("LATENCIA P95:", round(p95, 2), "ms")
print("RPS REAL:", round(total / duration, 2))
print("DURACION REAL:", round(duration, 2), "s")
