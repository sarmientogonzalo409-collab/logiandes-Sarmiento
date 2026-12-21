import requests
import time
import uuid

from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

BASE = "https://api.logiandes.local:18443/api"
CA = "security/tls/gateway/ca.crt"

TOKEN = Path(
    "security/keycloak/secrets/integraciones.jwt"
).read_text().strip()

TOTAL = 300
RPS = 30
WORKERS = 10

PREFIX = "PF-KEDA-LOAD-" + uuid.uuid4().hex[:8]

HEADERS = {
    "Authorization": f"Bearer {TOKEN}"
}

def crear_pedido(numero):

    payload = {
        "referencia": f"{PREFIX}-{numero:04d}",
        "cliente": "Cliente prueba carga Proyecto Final",
        "monto": "150.00",
        "simular_fallo": None
    }

    inicio = time.monotonic()

    try:
        response = requests.post(
            f"{BASE}/pedidos",
            json=payload,
            headers=HEADERS,
            verify=CA,
            timeout=15
        )

        pedido_id = None

        if response.status_code == 201:
            pedido_id = response.json()["pedido_id"]

        return (
            response.status_code,
            pedido_id,
            time.monotonic() - inicio
        )

    except requests.RequestException:

        return (
            "ERROR",
            None,
            time.monotonic() - inicio
        )

resultados = Counter()
pedidos = []
latencias = []

print("===== PRUEBA KEDA POR VOLUMEN =====")
print("PREFIJO:", PREFIX)
print("PEDIDOS OBJETIVO:", TOTAL)
print("RPS OBJETIVO:", RPS)
print("CONCURRENCIA:", WORKERS)

inicio = time.monotonic()

with ThreadPoolExecutor(max_workers=WORKERS) as pool:

    for offset in range(0, TOTAL, RPS):

        ciclo = time.monotonic()

        futuros = [
            pool.submit(crear_pedido, i)
            for i in range(
                offset + 1,
                min(offset + RPS, TOTAL) + 1
            )
        ]

        for futuro in futuros:

            codigo, pedido_id, latencia = futuro.result()

            resultados[codigo] += 1
            latencias.append(latencia)

            if pedido_id:
                pedidos.append(pedido_id)

        print(
            f"TOTAL={sum(resultados.values())} "
            f"HTTP201={resultados[201]} "
            f"HTTP429={resultados[429]} "
            f"ERROR={resultados['ERROR']}",
            flush=True
        )

        time.sleep(
            max(0, 1 - (time.monotonic() - ciclo))
        )

duracion = time.monotonic() - inicio

print("\n===== RESULTADO CREACION =====")
print("PREFIJO:", PREFIX)
print("SOLICITUDES:", sum(resultados.values()))
print("PEDIDOS CREADOS:", len(pedidos))
print("CODIGOS HTTP:", dict(resultados))
print("DURACION:", round(duracion, 2))
print("RPS REAL:", round(TOTAL / duracion, 2))
print("LATENCIA MEDIA MS:", round(
    sum(latencias) / len(latencias) * 1000, 2
))
