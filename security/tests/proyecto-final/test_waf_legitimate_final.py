from pathlib import Path
import requests
import uuid
import time

BASE = "https://api.logiandes.local:18443/api"
CA = "security/tls/gateway/ca.crt"

prefix = "PF-WAF-" + uuid.uuid4().hex[:8]

clients = [
    "Empresa Logistica Ecuador",
    "Transportes del Austro S.A.",
    "Distribuidora O'Connor",
    "Comercial Norte & Sur",
    "Importadora Internacional S.A.",
    "Distribuciones - Quito (Sucursal 02)"
]

session = requests.Session()
session.verify = CA
token = Path("security/keycloak/secrets/integraciones.jwt").read_text().strip()
session.headers.update({"Authorization": f"Bearer {token}"})

results = []

for i, client in enumerate(clients, 1):

    payload = {
        "referencia": f"{prefix}-{i}",
        "cliente": client,
        "monto": "125.50"
    }

    response = session.post(
        f"{BASE}/pedidos",
        json=payload,
        timeout=15
    )

    print(f"PRUEBA {i}")
    print("CLIENTE:", client)
    print("HTTP:", response.status_code)
    print("RESPUESTA:", response.text)
    print("-" * 60)

    results.append(response.status_code == 201)
    time.sleep(1)

print("PREFIJO:", prefix)
print("PRUEBAS EXITOSAS:", sum(results), "/", len(results))

assert all(results)
