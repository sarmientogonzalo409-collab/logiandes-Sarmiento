#!/usr/bin/env bash

set -euo pipefail

CONTAINER="${1:?Indicar contenedor PostgreSQL}"

docker exec -i -u postgres "$CONTAINER" \
psql -X -qAt -v ON_ERROR_STOP=1 \
-d logi <<'SQL'
BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;

SELECT format(
    'SELECT %L, count(*) FROM %I.%I;',
    schemaname || '.' || tablename,
    schemaname,
    tablename
)
FROM pg_tables
WHERE schemaname IN ('public','tarea5')
ORDER BY schemaname, tablename
\gexec

COMMIT;
SQL
