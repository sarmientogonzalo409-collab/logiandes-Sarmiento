BEGIN;

SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '30s';

ALTER TABLE tarea5.outbox
ADD COLUMN IF NOT EXISTS trace_context JSONB
NOT NULL DEFAULT '{}'::jsonb;

COMMENT ON COLUMN tarea5.outbox.trace_context IS
'Contexto W3C OpenTelemetry para propagacion asincrona de trazas';

COMMIT;
