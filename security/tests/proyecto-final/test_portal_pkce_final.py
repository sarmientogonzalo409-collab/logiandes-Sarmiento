import base64
import hashlib
import secrets
import os
import sys

from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse, parse_qs, urljoin

import requests
import jwt

os.umask(0o077)

BASE = "https://api.logiandes.local:18443"
ISSUER = "https://api.logiandes.local:8443/realms/logiandes"
OIDC = BASE + "/realms/logiandes/protocol/openid-connect"

CA = "security/tls/gateway/ca.crt"

REDIRECT = "http://localhost:8765/callback"

DIRECTORY = Path("security/keycloak/secrets")

usuario = sys.argv[1] if len(sys.argv) > 1 else "auditor1"

assert usuario in [
    "auditor1",
    "cliente1",
    "despachador1"
]

password = (
    DIRECTORY / f"{usuario}.password"
).read_text().strip()

verifier = secrets.token_urlsafe(64)

challenge = base64.urlsafe_b64encode(
    hashlib.sha256(verifier.encode()).digest()
).decode().rstrip("=")

state = secrets.token_urlsafe(32)

session = requests.Session()
session.verify = CA


class LoginParser(HTMLParser):

    def __init__(self):
        super().__init__()
        self.action = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        if tag == "form":
            if attrs.get("id") == "kc-form-login":
                self.action = attrs.get("action")


response = session.get(
    OIDC + "/auth",
    params={
        "client_id": "portal",
        "redirect_uri": REDIRECT,
        "response_type": "code",
        "scope": "openid",
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "state": state
    },
    timeout=30
)

print("AUTORIZACION HTTP:", response.status_code)

assert response.status_code == 200

parser = LoginParser()
parser.feed(response.text)

assert parser.action, "Formulario login no encontrado"

login_url = urljoin(BASE, parser.action)
if (urlparse(login_url).scheme == "https" and
    urlparse(login_url).netloc == "api.logiandes.local:8443"):
    login_url = login_url.replace(
        "https://api.logiandes.local:8443", BASE, 1
    )

assert urlparse(login_url).netloc == urlparse(BASE).netloc
assert urlparse(login_url).scheme == "https"

response = session.post(
    login_url,
    data={
        "username": usuario,
        "password": password,
        "credentialId": ""
    },
    allow_redirects=False,
    timeout=30
)

print("LOGIN HTTP:", response.status_code)

assert response.status_code in (302, 303)

location = response.headers["Location"]

parsed = urlparse(location)

assert f"{parsed.scheme}://{parsed.netloc}{parsed.path}" == REDIRECT

params = parse_qs(parsed.query)

assert params.get("state") == [state]
assert "code" in params, "No se recibio authorization code"

code = params["code"][0]

print("AUTHORIZATION CODE: RECIBIDO")
print("STATE: VALIDADO")
print("PKCE: S256")

response = session.post(
    OIDC + "/token",
    data={
        "grant_type": "authorization_code",
        "client_id": "portal",
        "redirect_uri": REDIRECT,
        "code": code,
        "code_verifier": verifier
    },
    timeout=30
)

print("TOKEN HTTP:", response.status_code)

assert response.status_code == 200

token = response.json()["access_token"]

import ssl

context = ssl.create_default_context(cafile=CA)

jwks = jwt.PyJWKClient(
    OIDC + "/certs",
    ssl_context=context
)

key = jwks.get_signing_key_from_jwt(token)

claims = jwt.decode(
    token,
    key.key,
    algorithms=["RS256"],
    audience="logiandes-api",
    issuer=ISSUER,
    options={"require": ["exp", "iss", "aud", "sub"]}
)

roles = claims.get("realm_access", {}).get("roles", [])

expected = {
    "auditor1": "auditor",
    "cliente1": "cliente-corporativo",
    "despachador1": "despachador"
}[usuario]

assert expected in roles

(DIRECTORY / f"{usuario}.jwt").write_text(token)

print("FIRMA RS256: VALIDA")
print("USUARIO:", claims.get("preferred_username"))
print("CLIENTE:", claims.get("azp"))
print("AUDIENCE:", claims.get("aud"))
print("ROLES:", roles)
print("RESULTADO: AUTHORIZATION CODE PKCE EXITOSO")
