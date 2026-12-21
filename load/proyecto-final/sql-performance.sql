\timing on
\pset pager off
\o /dev/null

SELECT format(
    'SELECT id, estado FROM tarea5.pedidos WHERE id = %L;',
    '8e086219-cf30-4d91-90cb-3b8984240bea'
)
FROM generate_series(1,100)
\gexec

SELECT format(
    'SELECT id, monto FROM tarea5.facturas WHERE pedido_id = %L;',
    '8e086219-cf30-4d91-90cb-3b8984240bea'
)
FROM generate_series(1,100)
\gexec

SELECT format(
    'SELECT count(*) FROM tarea5.outbox WHERE pedido_id = %L;',
    '8e086219-cf30-4d91-90cb-3b8984240bea'
)
FROM generate_series(1,100)
\gexec

\o
