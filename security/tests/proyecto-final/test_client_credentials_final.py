import base64
import json
import os
import sys
from pathlib import Path

import requests

os.umask(0o077)

base = "https://api.logiandes.local:18443"
issuer_base = "https://api.logiandes.local:8443"
realm = "/realms/logiandes"
ca = "security/tls/gateway/ca.crt"

directory = Path("security/keycloak/secrets")

secret = (directory / "integraciones.secret").read_text().strip()

response = requests.post(
    base + realm + "/protocol/openid-connect/token",
    data={
        "grant_type": "client_credentials",
        "client_id": "integraciones",
        "client_secret": secret
    },
    verify=ca,
    timeout=30
)

print("HTTP:", response.status_code)

if response.status_code != 200:
    print("ERROR: No se pudo obtener el token")

    try:
        error = response.json()
        print("TIPO:", error.get("error"))
        print("DESCRIPCION:", error.get("error_description"))
    except ValueError:
        print("Respuesta no JSON")
    sys.exit(1)

data = response.json()
token = data["access_token"]

(directory / "integraciones.jwt").write_text(token)

header, payload, signature = token.split(".")

def decode(part):
    part += "=" * (-len(part) % 4)
    return json.loads(base64.urlsafe_b64decode(part))

h = decode(header)
p = decode(payload)

print("ALGORITMO:", h.get("alg"))
print("KEY ID:", h.get("kid"))
print("ISSUER:", p.get("iss"))
print("AUDIENCE:", p.get("aud"))
print("CLIENTE:", p.get("azp"))
print("USUARIO:", p.get("preferred_username"))
print("ROLES:", p.get("realm_access", {}).get("roles"))
print("VIGENCIA:", data.get("expires_in"), "segundos")

audience = p.get("aud", [])
if isinstance(audience, str):
    audience = [audience]

assert h.get("alg") == "RS256"
assert p.get("iss") == issuer_base + realm
assert "logiandes-api" in audience
assert "cliente-corporativo" in p.get(
    "realm_access", {}
).get("roles", [])

print("RESULTADO: TOKEN EMITIDO CON CLAIMS ESPERADOS")
print("NOTA: FIRMA CRIPTOGRAFICA PENDIENTE DE VALIDAR")
