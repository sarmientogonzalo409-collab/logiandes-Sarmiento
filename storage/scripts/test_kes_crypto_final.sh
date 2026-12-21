#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

python3 - <<'PY'
import ssl
import json
import hmac
import base64
import urllib.request

URL = "https://10.0.21.51:7373"

context = ssl.create_default_context(
    cafile="tls/ca/ca.crt"
)

context.load_cert_chain(
    certfile="tls/minio-kes-client/public.crt",
    keyfile="tls/minio-kes-client/private.key"
)

def request(path, data):

    req = urllib.request.Request(
        URL + path,
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(
        req, context=context, timeout=30
    ) as response:
        return json.load(response)

keys = [
    "clave-minio-interna-1",
    "clave-pgbackups-1",
    "clave-documentos-1",
    "clave-documentos-2",
    "clave-evidencias-1"
]

for key in keys:

    print(f"===== {key} =====")

    dek = request(
        "/v1/key/generate/" + key,
        {}
    )

    decrypted = request(
        "/v1/key/decrypt/" + key,
        {"ciphertext": dek["ciphertext"]}
    )

    original = base64.b64decode(dek["plaintext"])

    recovered = base64.b64decode(
        decrypted["plaintext"]
    )

    if not hmac.compare_digest(original, recovered):
        raise SystemExit("ERROR: DEK no coincide")

    print("Generacion DEK: OK")
    print("Descifrado DEK: OK")
    print("Integridad criptografica: OK")
    print()

print("RESULTADO: 5/5 claves validadas")
PY
