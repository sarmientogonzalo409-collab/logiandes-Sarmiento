from pathlib import Path
import requests
from datetime import datetime

BASE = "https://api.logiandes.local:18443/api"
CA = "security/tls/gateway/ca.crt"

session = requests.Session()
session.verify = CA
token = Path("security/keycloak/secrets/integraciones.jwt").read_text().strip()
session.headers.update({"Authorization": f"Bearer {token}"})

tests = [
    ("CONTROL LEGITIMO", "/health", {}, 200),
    ("SQL INJECTION", "/pedidos", {
        "id": "1' OR '1'='1"
    }, 403),
    ("XSS", "/pedidos", {
        "consulta": "<script>alert(1)</script>"
    }, 403),
    ("CONTROL POSTERIOR", "/health", {}, 200)
]

results = []

print("FECHA:", datetime.now().astimezone().isoformat())

for name, path, params, expected in tests:

    response = session.get(
        BASE + path,
        params=params,
        timeout=10
    )

    success = response.status_code == expected

    print("\n===== PRUEBA:", name, "=====")
    print("SOLICITUD:", response.request.url)
    print("HTTP RECIBIDO:", response.status_code)
    print("HTTP ESPERADO:", expected)
    print("RESPUESTA:", response.text[:300])
    print("RESULTADO:", "OK" if success else "FALLO")

    results.append(success)

print("\nTOTAL EXITOSAS:", sum(results), "/", len(results))

assert all(results), "Existen pruebas pendientes de corregir"
