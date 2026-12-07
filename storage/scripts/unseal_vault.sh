#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

python3 - <<'PY'
import json
import ssl
import urllib.request

URL = "https://10.0.21.50:8200"

context = ssl.create_default_context(
    cafile="tls/ca/ca.crt"
)

def request(path, data=None):
    body = None if data is None else json.dumps(data).encode()

    req = urllib.request.Request(
        URL + path,
        data=body,
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(
        req, context=context, timeout=30
    ) as response:
        return json.load(response)

status = request("/v1/sys/seal-status")

if not status["initialized"]:
    raise SystemExit("ERROR: Vault no inicializado")

if not status["sealed"]:
    print("Vault ya esta desellado")
    raise SystemExit(0)

with open("secrets/vault/vault-init.json") as f:
    data = json.load(f)

threshold = data["unseal_threshold"]

for index, key in enumerate(data["unseal_keys_b64"]):
    if not status["sealed"]:
        break

    print(f"===== PARTE DE DESELLADO {index+1} =====")

    status = request("/v1/sys/unseal", {"key": key})

    print("Sellado:", status["sealed"])
    print("Progreso:", status["progress"], "/", threshold)

if status["sealed"]:
    raise SystemExit("ERROR: Vault permanece sellado")

print("OK: Vault desellado correctamente")
PY

echo "===== ESTADO FINAL ====="

docker exec logiandes-storage-vault-1 vault status
