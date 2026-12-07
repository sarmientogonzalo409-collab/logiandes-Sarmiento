#!/usr/bin/env bash

set -euo pipefail
umask 077

cd "$(dirname "$0")/.."

mkdir -p secrets/kes

chmod 700 secrets/kes

python3 - <<'PY'
import json
import os
import subprocess
from pathlib import Path

binary = "secrets/kes-bin/kes-linux-amd64"

def identity(cert):
    import re

    output = subprocess.check_output(
        [binary, "identity", "of", cert],
        text=True
    )

    matches = re.findall(
        r"\b[0-9a-fA-F]{64}\b",
        output
    )

    if len(matches) != 1:
        raise SystemExit(
            f"ERROR: Identidad invalida para {cert}"
        )

    return matches[0].lower()

admin = identity("tls/kes-admin/public.crt")

minio = identity("tls/minio-kes-client/public.crt")

with open("secrets/vault/kes-approle.json") as f:
    credentials = json.load(f)

config = Path("kes/config.template.yaml").read_text()

values = {
    "@ADMIN_IDENTITY@": admin,
    "@MINIO_IDENTITY@": minio,
    "@ROLE_ID@": credentials["role_id"],
    "@SECRET_ID@": credentials["secret_id"]
}

for placeholder, value in values.items():
    config = config.replace(placeholder, value)

target = Path("secrets/kes/config.yaml")

target.write_text(config)

os.chmod(target, 0o600)

print("Identidad administrativa incorporada: OK")
print("Identidad cliente MinIO incorporada: OK")
print("Credenciales AppRole incorporadas: OK")
print("Configuracion KES generada: OK")
PY
