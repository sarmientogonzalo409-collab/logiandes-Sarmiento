import jwt
import requests
from pathlib import Path

BASE = "https://api.logiandes.local:18443"
ISSUER = "https://api.logiandes.local:8443/realms/logiandes"
CA = "security/tls/gateway/ca.crt"

token = Path(
    "security/keycloak/secrets/integraciones.jwt"
).read_text().strip()

response = requests.get(
    BASE + "/realms/logiandes/protocol/openid-connect/certs",
    verify=CA,
    timeout=15
)

response.raise_for_status()

header = jwt.get_unverified_header(token)

jwk = next(
    key for key in response.json()["keys"]
    if key["kid"] == header["kid"]
)

public_key = jwt.PyJWK.from_dict(jwk).key

claims = jwt.decode(
    token,
    public_key,
    algorithms=["RS256"],
    audience="logiandes-api",
    issuer=ISSUER,
    options={"require": ["exp", "iss", "aud"]}
)

assert "cliente-corporativo" in claims.get(
    "realm_access", {}
).get("roles", [])

print("FIRMA RS256: VALIDA")
print("ISSUER: VALIDO")
print("AUDIENCE: VALIDA")
print("EXPIRACION: VALIDA")
print("ROL: VALIDO")
print("RESULTADO: JWT VALIDADO CRIPTOGRAFICAMENTE")
