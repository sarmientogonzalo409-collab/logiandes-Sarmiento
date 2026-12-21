import base64
from pathlib import Path

import requests

BASE = "https://api.logiandes.local:18443"

CA = "security/tls/gateway/ca.crt"

PEDIDO = "9c2719ff-b01b-40f2-8975-f950689dc76d"

URL = f"{BASE}/api/pedidos/{PEDIDO}"

token = Path(
    "security/keycloak/secrets/integraciones.jwt"
).read_text().strip()

header, payload, signature = token.split(".")

raw_signature = bytearray(
    base64.urlsafe_b64decode(
        signature + "=" * (-len(signature) % 4)
    )
)

raw_signature[0] ^= 1

modified_signature = base64.urlsafe_b64encode(
    raw_signature
).decode().rstrip("=")

modified_token = (
    f"{header}.{payload}.{modified_signature}"
)

tests = [
    ("SIN TOKEN", None, 401),
    ("TOKEN INVALIDO", "token-invalido", 401),
    ("FIRMA MANIPULADA", modified_token, 401),
    ("TOKEN VALIDO", token, 200)
]

passed = 0

for name, credential, expected in tests:

    headers = {}

    if credential:
        headers["Authorization"] = f"Bearer {credential}"

    response = requests.get(
        URL,
        headers=headers,
        verify=CA,
        timeout=20
    )

    success = response.status_code == expected

    print("=" * 50)
    print("PRUEBA:", name)
    print("HTTP ESPERADO:", expected)
    print("HTTP OBTENIDO:", response.status_code)
    print("RESULTADO:", "PASS" if success else "FAIL")

    passed += int(success)

print("=" * 50)
print(f"PRUEBAS EXITOSAS: {passed}/{len(tests)}")

assert passed == len(tests)
