#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

export KES_SERVER="https://10.0.21.51:7373"
export KES_CLIENT_CERT="$PWD/tls/kes-admin/public.crt"
export KES_CLIENT_KEY="$PWD/tls/kes-admin/private.key"
export SSL_CERT_FILE="$PWD/tls/ca/ca.crt"

exec secrets/kes-bin/kes-linux-amd64 "$@"
