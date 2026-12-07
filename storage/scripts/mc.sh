#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

docker run --rm \
  --network logiandes-data \
  -v "$PWD/secrets/mc-config:/root/.mc" \
  logiandes/minio-mc:1.0 "$@"
