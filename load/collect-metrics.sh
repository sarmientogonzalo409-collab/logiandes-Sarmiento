#!/usr/bin/env bash

set -uo pipefail

PROFILE="${1:-ramp}"
RUN_ID="${2:-$(date +%Y%m%d-%H%M%S)}"
DURATION="${3:-900}"
INTERVAL=15

OUTPUT="evidencias/tarea7/E718-${PROFILE}-${RUN_ID}-cluster.txt"

START=$(date +%s)
NEXT=$START

while [ $(($(date +%s) - START)) -lt "$DURATION" ]
do
    {
        echo
        echo "========================================"
        echo "TIMESTAMP: $(date -Is)"
        echo "========================================"

        echo "=== REPLICAS ==="

        kubectl get deployments -n logiandes \
        pedidos facturacion facturacion-worker \
        notificaciones rastreo

        echo "=== HPA ==="
        kubectl get hpa -n logiandes

        echo "=== KEDA ==="
        kubectl get scaledobjects -n logiandes

        echo "=== CPU Y MEMORIA POR CONTENEDOR ==="
        kubectl top pods -n logiandes --containers

        echo "=== RECURSOS DEL NODO ==="
        kubectl top nodes

    } 2>&1 | tee -a "$OUTPUT"

    NEXT=$((NEXT + INTERVAL))
    DELAY=$((NEXT - $(date +%s)))

    if [ "$DELAY" -gt 0 ]; then
        sleep "$DELAY"
    fi

done

echo "MONITOREO FINALIZADO: $(date -Is)" | tee -a "$OUTPUT"
