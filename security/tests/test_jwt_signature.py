import ssl
from pathlib import Path

import jwt
from jwt import PyJWKClient

ISSUER = "https://api.logiandes.local:8443/realms/logiandes"
AUDIENCE = "logiandes-api"

JWKS_URL = ISSUER + "/protocol/openid-connect/certs"

context = ssl.create_default_context(
    cafile="security/tls/gateway/ca.crt"
)

token = Path(
    "security/keycloak/secrets/integraciones.jwt"
).read_text().strip()

jwks_client = PyJWKClient(
    JWKS_URL,
    ssl_context=context,
    timeout=10
)

key = jwks_client.get_signing_key_from_jwt(token)

claims = jwt.decode(
    token,
    key.key,
    algorithms=["RS256"],
    issuer=ISSUER,
    audience=AUDIENCE,
    options={
        "require": [
            "exp",
            "iss",
            "aud",
            "sub"
        ]
    }
)

roles = claims.get("realm_access", {}).get("roles", [])

assert "cliente-corporativo" in roles

print("FIRMA RS256: VALIDA")
print("CERTIFICADO TLS: VALIDADO")
print("ISSUER:", claims["iss"])
print("AUDIENCE:", claims["aud"])
print("EXPIRACION: VALIDA")
print("CLIENTE:", claims.get("azp"))
print("ROLES:", roles)
print("RESULTADO: VALIDACION CRIPTOGRAFICA EXITOSA")
