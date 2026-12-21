\set QUIET 1

BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;

SET LOCAL TIME ZONE 'UTC';

SELECT format(
    'SELECT %L, count(*),
     md5(COALESCE(string_agg(
         md5(to_jsonb(t)::text),
         '''' ORDER BY md5(to_jsonb(t)::text)
     ), ''''))
     FROM %I.%I t;',
    schemaname || '.' || tablename,
    schemaname,
    tablename
)
FROM pg_tables
WHERE schemaname = 'tarea5'
ORDER BY tablename
\gexec

COMMIT;
