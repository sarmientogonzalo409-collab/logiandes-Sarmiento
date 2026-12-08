#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

TYPE="${1:-diff}"

case "$TYPE" in
  full|diff) ;;
  *) echo "Tipo de respaldo no valido"; exit 1 ;;
esac

DC=(bash scripts/compose-tarea4.sh)

PRIMARY=""

for NODE in pg1 pg2 pg3; do

  if "${DC[@]}" exec -T "$NODE" \
    curl -fsS --max-time 3 \
    http://127.0.0.1:8008/primary \
    >/dev/null 2>&1; then

    PRIMARY="$NODE"
    break

  fi

done

if [ -z "$PRIMARY" ]; then
  echo "ERROR: No se encontro un nodo primario"
  exit 1
fi

echo "========================================"
echo "LOGIANDES - TAREA 4"
echo "Fecha: $(date -Iseconds)"
echo "Primario: $PRIMARY"
echo "Tipo de respaldo: $TYPE"
echo "========================================"

FAILED=0

for REPO in 1 2; do

  echo "===== RESPALDO REPO${REPO} ====="

  if "${DC[@]}" exec -T "$PRIMARY" \
    pgbackrest --stanza=logiandes \
    --repo="$REPO" \
    --type="$TYPE" --start-fast backup; then

    echo "OK: Respaldo repo${REPO} completado"

  else

    echo "ERROR: Fallo respaldo repo${REPO}"
    FAILED=1

  fi

done

echo "===== ESTADO DE LOS REPOSITORIOS ====="

if ! "${DC[@]}" exec -T "$PRIMARY" \
  pgbackrest --stanza=logiandes info; then
  FAILED=1
fi

if [ "$FAILED" -ne 0 ]; then
  echo "ERROR: Uno o mas procesos fallaron"
  exit 1
fi

echo "OK: Respaldos completados en ambos repositorios"
