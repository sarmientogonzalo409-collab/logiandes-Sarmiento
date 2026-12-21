import time
import requests
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

URL = "https://api.logiandes.local:18443/api/health"
CA = "security/tls/gateway/ca.crt"

DURACION = 180
RPS = 15
WORKERS = 10

def solicitar():
    inicio = time.monotonic()

    try:
        respuesta = requests.get(
            URL,
            verify=CA,
            timeout=5
        )

        return (
            respuesta.status_code,
            time.monotonic() - inicio
        )

    except requests.RequestException:
        return ("ERROR", time.monotonic() - inicio)

resultados = Counter()
latencias = []

print("===== PRUEBA DE CARGA HPA =====")
print("DURACION:", DURACION, "segundos")
print("RPS OBJETIVO:", RPS)
print("CONCURRENCIA:", WORKERS)

inicio = time.monotonic()

with ThreadPoolExecutor(max_workers=WORKERS) as pool:

    while time.monotonic() - inicio < DURACION:

        ciclo = time.monotonic()

        futuros = [
            pool.submit(solicitar)
            for _ in range(RPS)
        ]

        for futuro in futuros:
            codigo, latencia = futuro.result()
            resultados[codigo] += 1
            latencias.append(latencia)

        transcurrido = time.monotonic() - inicio

        print(
            f"TIEMPO={transcurrido:.1f}s "
            f"TOTAL={sum(resultados.values())} "
            f"HTTP200={resultados[200]} "
            f"HTTP429={resultados[429]} "
            f"ERROR={resultados['ERROR']}",
            flush=True
        )

        time.sleep(
            max(0, 1 - (time.monotonic() - ciclo))
        )

total = sum(resultados.values())
duracion_real = time.monotonic() - inicio

print("\n===== RESULTADO FINAL =====")
print("SOLICITUDES:", total)
print("DURACION REAL:", round(duracion_real, 2))
print("RPS REAL:", round(total / duracion_real, 2))
print("CODIGOS HTTP:", dict(resultados))
print("EXITO:", round(resultados[200] / total * 100, 2), "%")
print("LATENCIA MEDIA:", round(
    sum(latencias) / len(latencias) * 1000, 2
), "ms")
