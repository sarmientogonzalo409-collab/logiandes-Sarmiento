#!/usr/bin/env bash

set -euo pipefail

echo "FECHA: $(date -Is)"

output=$(kubectl exec -n logiandes \
    logiandes-rabbitmq-server-1 \
    -c rabbitmq -- rabbitmqctl list_queues \
    -p logiandes name messages_ready \
    messages_unacknowledged --timeout 30)

printf '%s\n' "$output" | awk '
$1 ~ /\.dlq$/ {
    total = $2 + $3
    printf "COLA: %s MENSAJES: %d\n", $1, total
    if (total > 0) {
        printf "ALERTA: %s contiene mensajes no procesables\n", $1
        alerts++
    }
    queues++
    messages += total
}
END {
    printf "DLQ MONITOREADAS: %d\n", queues
    printf "TOTAL MENSAJES DLQ: %d\n", messages
    printf "TOTAL ALERTAS: %d\n", alerts
    if (queues != 6) exit 2
    if (alerts > 0) exit 1
}'
