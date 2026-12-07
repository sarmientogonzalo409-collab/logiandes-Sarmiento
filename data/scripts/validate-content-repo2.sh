#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

hash_table() {
    docker exec -u postgres "$1" \
        psql -X -qAt -v ON_ERROR_STOP=1 \
        -d logi \
        -c 'SELECT row_to_json(t)::text
            FROM public.pedidos_conf t
            ORDER BY row_to_json(t)::text COLLATE "C";' \
        | sha256sum | awk '{print $1}'
}

echo "LOGIANDES - TAREA 4"
echo "VALIDACION DE INTEGRIDAD DEL CONTENIDO"
date -Iseconds

original=$(hash_table logiandes-data-pg2-1)
restored=$(hash_table logiandes-data-restore-repo2-1)

echo
echo "Tabla: public.pedidos_conf"
echo "SHA256 original:   $original"
echo "SHA256 restaurado: $restored"

if [[ "$original" == "$restored" ]]; then
    echo "RESULTADO: CONTENIDO IDENTICO"
else
    echo "RESULTADO: EXISTEN DIFERENCIAS"
    exit 1
fi
