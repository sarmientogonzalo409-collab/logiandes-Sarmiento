#!/bin/sh
# Ejecutar en la RÉPLICA promovida: compara lo confirmado al cliente con lo que sobrevivió
[ -s /out/acks.log ] || { echo "No hay /out/acks.log: ¿ejecutó el writer?"; exit 1; }
REC=$(psql -qtAX -c "SELECT pg_is_in_recovery()")
MAX=$(psql -qtAX -c "SELECT coalesce(max(id),0) FROM pedidos_conf")
ULT=$(tail -n 1 /out/acks.log | cut -d' ' -f1)
PERDIDOS=$(awk -v m="$MAX" '$1 > m' /out/acks.log | wc -l)
T_MAX=$(awk -v m="$MAX" '$1 == m {print $2}' /out/acks.log)
T_ULT=$(tail -n 1 /out/acks.log | cut -d' ' -f2)
echo "=========== Resultado del failover ==========="
echo " ¿Sigue en recuperación (standby)? .... $REC   (f = ya es primario)"
echo " Último pedido confirmado al cliente .. id $ULT"
echo " Último pedido en el nuevo primario ... id $MAX"
echo " Pedidos confirmados y PERDIDOS ....... $PERDIDOS"
if [ -n "$T_MAX" ] && [ -n "$T_ULT" ]; then
  echo " RPO observado ........................ $((T_ULT - T_MAX)) s de escrituras"
fi
echo "=============================================="
