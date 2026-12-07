#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

count_tables() {

    local container="$1"

    docker exec -i -u postgres "$container" \
        psql -X -v ON_ERROR_STOP=1 -d logi -At <<'SQL'
SELECT format(
    'SELECT %L, count(*) FROM %I.%I;',
    schemaname || '.' || tablename,
    schemaname,
    tablename
)
FROM pg_tables
WHERE schemaname NOT IN (
    'pg_catalog',
    'information_schema'
)
ORDER BY schemaname, tablename
\gexec
SQL
}

ORIGINAL="../storage/evidencias/E117_Conteo_Original.txt"
RESTORED="../storage/evidencias/E118_Conteo_Restaurado.txt"

echo "LOGIANDES - TAREA 4"
echo "VALIDACION FUNCIONAL DE RESTAURACION"
date -Iseconds

echo
echo "===== BASE DE DATOS ORIGINAL ====="

count_tables logiandes-data-pg2-1 \
    | tee "$ORIGINAL"

echo
echo "===== BASE DE DATOS RESTAURADA ====="

count_tables logiandes-data-restore-repo2-1 \
    | tee "$RESTORED"

echo
echo "===== COMPARACION ====="

if diff -u "$ORIGINAL" "$RESTORED"; then
    echo "OK: Conteo de registros coincidente"
else
    echo "AVISO: Existen diferencias de registros"
    echo "Revisar transacciones posteriores al respaldo"
fi
