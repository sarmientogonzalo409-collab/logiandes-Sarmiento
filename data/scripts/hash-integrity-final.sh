#!/usr/bin/env bash

set -euo pipefail

CONTAINER="${1:?Indicar contenedor PostgreSQL}"

TABLES=(
    public.pedidos_conf
    tarea5.compensaciones
    tarea5.creditos
    tarea5.facturas
    tarea5.inbox
    tarea5.notificaciones
    tarea5.outbox
    tarea5.pedidos
    tarea5.rastreo
    tarea5.saga_state
    tarea5.vehiculos
)

for TABLE in "${TABLES[@]}"; do

    HASH=$(
        docker exec -u postgres "$CONTAINER" \
        psql -X -qAt -v ON_ERROR_STOP=1 \
        -d logi \
        -c "SET TIME ZONE 'UTC';
            SET DateStyle TO 'ISO, YMD';
            SELECT row_to_json(t)::text
            FROM $TABLE t
            ORDER BY row_to_json(t)::text COLLATE \"C\";" \
        | sha256sum | awk '{print $1}'
    )

    printf '%s|%s\n' "$TABLE" "$HASH"

done
