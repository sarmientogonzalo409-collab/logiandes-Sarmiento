#!/bin/sh
# Cliente de pedidos: inserta cada 0,2 s en el primario y registra cada confirmación (ACK)
: > /out/acks.log
i=0
echo "Escribiendo pedidos en el primario (Ctrl+C para salir)"
while true; do
  i=$((i + 1))
  if id=$(psql -h primary -U postgres -d logi -qtAX \
          -c "INSERT INTO pedidos_conf(ref) VALUES ('P-$i') RETURNING id" 2>/dev/null); then
    echo "$id $(date +%s)" >> /out/acks.log
    echo "$(date +%T)  ACK  pedido id=$id"
  else
    echo "$(date +%T)  ERROR: el primario no responde"
  fi
  sleep 0.2
done
