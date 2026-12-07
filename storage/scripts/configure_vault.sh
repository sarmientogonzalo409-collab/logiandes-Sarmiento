#!/usr/bin/env bash

set -euo pipefail
umask 077

cd "$(dirname "$0")/.."

python3 - <<'PY'
import json
import ssl
import urllib.request
import urllib.error
import os
from pathlib import Path

URL = "https://10.0.21.50:8200"

context = ssl.create_default_context(
    cafile="tls/ca/ca.crt"
)

with open("secrets/vault/vault-init.json") as f:
    root_token = json.load(f)["root_token"]

def request(path, data=None, method=None, token=None):

    body = None if data is None else json.dumps(data).encode()

    headers = {
        "Content-Type": "application/json"
    }

    if token:
        headers["X-Vault-Token"] = token

    req = urllib.request.Request(
        URL + "/v1/" + path,
        data=body,
        headers=headers,
        method=method
    )

    try:
        with urllib.request.urlopen(
            req, context=context, timeout=30
        ) as response:

            content = response.read()

            return json.loads(content) if content else {}

    except urllib.error.HTTPError as error:
        raise SystemExit(
            f"ERROR HTTP {error.code}: {path}"
        )

def admin(path, data=None, method=None):
    return request(path, data, method, root_token)

print("===== ESTADO DE VAULT =====")

status = request("sys/seal-status")

if not status["initialized"] or status["sealed"]:
    raise SystemExit("ERROR: Vault no disponible")

print("Vault inicializado y desellado")

print("===== MOTOR KV =====")

mounts = admin("sys/mounts")

if "kes-kv/" not in mounts:

    admin("sys/mounts/kes-kv", {
        "type": "kv",
        "options": {"version": "1"}
    })

    print("Motor kes-kv creado")

else:
    mount = mounts["kes-kv/"]

    if mount["type"] != "kv" or \
       mount.get("options", {}).get("version", "1") != "1":
        raise SystemExit("ERROR: Motor KV incompatible")

    print("Motor kes-kv ya existe")

print("===== POLITICA KES =====")

policy = Path("vault/kes-policy.hcl").read_text()

admin("sys/policies/acl/kes-policy", {
    "policy": policy
})

print("Politica kes-policy registrada")

print("===== AUTENTICACION APPROLE =====")

auth = admin("sys/auth")

if "approle/" not in auth:

    admin("sys/auth/approle", {
        "type": "approle"
    })

    print("AppRole habilitado")

else:
    print("AppRole ya habilitado")

print("===== ROL KES-SERVER =====")

admin("auth/approle/role/kes-server", {
    "token_policies": ["kes-policy"],
    "token_period": "5m",
    "token_num_uses": 0,
    "secret_id_num_uses": 0,
    "secret_id_ttl": "0",
    "bind_secret_id": True
})

print("Rol kes-server configurado")

credentials = Path("secrets/vault/kes-approle.json")

if not credentials.exists():

    role = admin(
        "auth/approle/role/kes-server/role-id"
    )["data"]["role_id"]

    secret = admin(
        "auth/approle/role/kes-server/secret-id",
        {}
    )["data"]["secret_id"]

    with credentials.open("x") as f:
        json.dump({
            "role_id": role,
            "secret_id": secret
        }, f, indent=2)

    os.chmod(credentials, 0o600)

    print("Credenciales AppRole generadas")

else:
    print("Credenciales existentes conservadas")

print("===== VALIDACION APPROLE =====")

with credentials.open() as f:
    approle = json.load(f)

login = request(
    "auth/approle/login",
    approle
)

auth_data = login["auth"]
token = auth_data["client_token"]

print("Autenticacion AppRole: OK")
print("Politicas:", auth_data["policies"])
print("Token renovable:", auth_data["renewable"])
print("Duracion del token:", auth_data["lease_duration"])

request(
    "auth/token/revoke-self",
    {},
    token=token
)

print("Token de prueba revocado")

print("===== CONFIGURACION COMPLETADA =====")

PY
