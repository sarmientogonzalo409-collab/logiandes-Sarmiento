#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

exec docker compose \
  -f compose.yaml \
  -f compose.postgres.yaml \
  -f compose.haproxy.yaml \
  -f compose.backup.yaml \
  -f compose.pgbackrest.yaml \
  -f compose.pitr.yaml \
  -f compose.repo2.yaml \
  "$@"
