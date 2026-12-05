#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

TYPE="${1:-diff}"

case "$TYPE" in
  full|diff) ;;
  *) echo "Tipo de respaldo no valido"; exit 1 ;;
esac

DC=(
  docker compose
  -f compose.yaml
  -f compose.postgres.yaml
  -f compose.haproxy.yaml
  -f compose.backup.yaml
  -f compose.pgbackrest.yaml
)

PRIMARY=""

for NODE in pg1 pg2 pg3; do

  if RESULT=$("${DC[@]}" exec -T "$NODE" \
    curl -fsS --max-time 3 \
    http://127.0.0.1:8008/primary 2>/dev/null); then

    PRIMARY="$NODE"
    break

  fi

done

if [ -z "$PRIMARY" ]; then
  echo "ERROR: No se encontro un nodo primario"
  exit 1
fi

echo "========================================"
echo "Fecha: $(date -Iseconds)"
echo "Primario: $PRIMARY"
echo "Tipo de respaldo: $TYPE"
echo "========================================"

"${DC[@]}" exec -T "$PRIMARY" \
  pgbackrest --stanza=logiandes \
  --type="$TYPE" --start-fast backup

"${DC[@]}" exec -T "$PRIMARY" \
  pgbackrest --stanza=logiandes info

echo "Respaldo finalizado correctamente"

