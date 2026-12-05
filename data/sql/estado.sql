-- Ejecutar en el PRIMARIO: estado de la replicación
\x on
SELECT application_name,
       state,
       sync_state,
       pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn) AS bytes_pendientes,
       replay_lag
  FROM pg_stat_replication;
\x off
SHOW synchronous_standby_names;
