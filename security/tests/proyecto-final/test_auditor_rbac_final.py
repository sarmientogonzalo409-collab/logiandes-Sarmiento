from pathlib import Path
import uuid
import requests

BASE = "https://api.logiandes.local:18443/api"
CA = "security/tls/gateway/ca.crt"

PEDIDO = "9c2719ff-b01b-40f2-8975-f950689dc76d"

token = Path(
    "security/keycloak/secrets/auditor1.jwt"
).read_text().strip()

session = requests.Session()
session.verify = CA

session.headers.update({
    "Authorization": f"Bearer {token}"
})

reference = "PF-RBAC-AUDITOR-" + uuid.uuid4().hex[:8]

tests = [
    (
        "AUDITOR CONSULTA PEDIDO",
        "GET",
        f"/pedidos/{PEDIDO}",
        None,
        200
    ),
    (
        "AUDITOR CONSULTA FACTURA",
        "GET",
        f"/pedidos/{PEDIDO}/factura",
        None,
        200
    ),
    (
        "AUDITOR INTENTA CREAR PEDIDO",
        "POST",
        "/pedidos",
        {
            "referencia": reference,
            "cliente": "Prueba auditor Proyecto Final",
            "monto": 100
        },
        403
    )
]

passed = 0

for name, method, path, body, expected in tests:

    response = session.request(
        method,
        BASE + path,
        json=body,
        timeout=20
    )

    success = response.status_code == expected

    print("=" * 50)
    print("PRUEBA:", name)
    print("HTTP ESPERADO:", expected)
    print("HTTP OBTENIDO:", response.status_code)
    print("RESPUESTA:", response.text)
    print("RESULTADO:", "PASS" if success else "FAIL")

    passed += int(success)

print("=" * 50)
print("REFERENCIA PRUEBA:", reference)
print(f"PRUEBAS EXITOSAS: {passed}/{len(tests)}")

assert passed == len(tests)
