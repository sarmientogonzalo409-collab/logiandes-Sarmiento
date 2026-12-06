#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

MODE="${1:-ASYNC}"

case "$MODE" in
  ASYNC|SYNC|QUORUM) ;;
  *) echo "Modo no valido"; exit 1 ;;
esac

DC=(
  docker compose
  -f compose.yaml
  -f compose.postgres.yaml
  -f compose.haproxy.yaml
  -f compose.backup.yaml
  -f compose.pgbackrest.yaml
)

RUN_ID="${MODE}-$(date +%s)"

OUT="evidencias/${RUN_ID}"

mkdir -p "$OUT"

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
  echo "ERROR: No se encontro el primario"
  exit 1
fi

CID=$("${DC[@]}" ps -q "$PRIMARY")

echo "Experimento: $RUN_ID"
echo "Primario inicial: $PRIMARY"
echo "Contenedor: $CID"
echo "$PRIMARY" > "$OUT/old_primary.txt"

"${DC[@]}" exec -T "$PRIMARY" \
  patronictl -c /etc/patroni/patroni.yml list \
  > "$OUT/cluster_before.txt"

"${DC[@]}" exec -T "$PRIMARY" \
  psql -d postgres -c "
  SHOW synchronous_standby_names;
  SHOW synchronous_commit;
  SELECT application_name,state,sync_state
  FROM pg_stat_replication;
  " > "$OUT/replication_before.txt"

docker update --restart=no "$CID"

echo "Iniciando carga durante 120 segundos"

"${DC[@]}" exec -T client \
  python3 -u - "$RUN_ID" 120 \
  < scripts/writer_ha.py \
  > "$OUT/writer.csv" &

WRITER_PID=$!

sleep 30

if ! kill -0 "$WRITER_PID" 2>/dev/null ||
   ! grep -q ',ACK,' "$OUT/writer.csv"; then

  docker update --restart=unless-stopped "$CID"
  echo "ERROR: Generador de carga no operativo"
  exit 1
fi

echo "Provocando caida abrupta de $PRIMARY"

date +%s.%N > "$OUT/failure_epoch.txt"
date -Iseconds > "$OUT/failure_datetime.txt"

docker kill --signal=SIGKILL "$CID"

date +%s.%N > "$OUT/kill_completed_epoch.txt"

echo "Esperando que finalice el generador"

wait "$WRITER_PID"

echo "===== ESTADO POSTERIOR ====="

"${DC[@]}" exec -T client \
  psql -X -A -t -v ON_ERROR_STOP=1 -c "
  SELECT inet_server_addr(), pg_is_in_recovery();
  " | tee "$OUT/new_primary.txt"

"${DC[@]}" exec -T client \
  psql -X -A -t -v ON_ERROR_STOP=1 -c "
  SELECT ref FROM pedidos_conf
  WHERE ref LIKE '${RUN_ID}-%'
  ORDER BY ref;
  " > "$OUT/surviving_refs.txt"

echo "Evidencias guardadas en: $OUT"
echo "El antiguo primario permanece detenido"

