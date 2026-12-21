import requests
from pathlib import Path
import time
import uuid

BASE = "https://api.logiandes.local:18443/api"

session = requests.Session()
session.verify = "security/tls/gateway/ca.crt"

token = Path(
    "security/keycloak/secrets/integraciones.jwt"
).read_text().strip()

session.headers.update({
    "Authorization": f"Bearer {token}"
})

print("AUTENTICACION JWT: HABILITADA")


prefix = "PF-INTEGRAL-FINAL-" + uuid.uuid4().hex[:8]

cases = [
    ("NORMAL", None, "CONFIRMADO"),
    ("SIN_CREDITO", "SIN_CREDITO", "CANCELADO"),
    ("SIN_VEHICULO", "SIN_VEHICULO", "CANCELADO"),
    ("FALLO_CONFIRMACION", "FALLO_CONFIRMACION", "CANCELADO")
]

orders = []

print("PREFIJO DE PRUEBA:", prefix)

for name, failure, expected in cases:

    payload = {
        "referencia": f"{prefix}-{name}",
        "cliente": "Cliente prueba Proyecto Final",
        "monto": "150.00",
        "simular_fallo": failure
    }

    response = session.post(
        f"{BASE}/pedidos",
        json=payload,
        timeout=15
    )

    print("\nESCENARIO:", name)
    print("HTTP:", response.status_code)
    print("RESPUESTA:", response.text)

    assert response.status_code == 201

    orders.append((
        name,
        response.json()["pedido_id"],
        expected
    ))

print("\n===== VALIDACION ESTADOS FINALES =====")

for name, order_id, expected in orders:

    deadline = time.monotonic() + 120
    state = None

    while time.monotonic() < deadline:

        response = session.get(
            f"{BASE}/pedidos/{order_id}",
            timeout=10
        )

        response.raise_for_status()
        state = response.json()["estado"]

        if state in ("CONFIRMADO", "CANCELADO"):
            break

        time.sleep(2)

    print(
        f"ESCENARIO={name} "
        f"PEDIDO={order_id} "
        f"ESTADO={state} "
        f"ESPERADO={expected}"
    )

    assert state == expected, name

print("\nRESULTADO: 4 DE 4 PRUEBAS EXITOSAS")
print("PREFIJO:", prefix)
