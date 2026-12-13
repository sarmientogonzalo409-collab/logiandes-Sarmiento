#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/../.."

echo "===== PRUEBA DE RESILIENCIA ====="
date

sleep 60

echo "===== DETENCION DE FACTURACION ====="
date

PID=$(cat services/runtime/pids/facturacion.pid)

if ! ps -p "$PID" -o args= | grep -q 'services.facturacion.worker'; then
    echo "ERROR: PID de facturacion no valido"
    exit 1
fi

kill -TERM "$PID"

sleep 65

echo "===== RECUPERACION DE FACTURACION ====="
date

bash services/scripts/start_workers.sh

sleep 55

echo "===== ESTADO PREVIO DE BROKERS ====="
date

kubectl get pods -n logiandes -o wide

kubectl wait -n logiandes \
    --for=condition=Ready \
    pod/logiandes-rabbitmq-server-0 \
    pod/logiandes-rabbitmq-server-1 \
    pod/logiandes-rabbitmq-server-2 \
    --timeout=60s

echo "===== CAIDA CONTROLADA BROKER 0 ====="
date

kubectl delete pod logiandes-rabbitmq-server-0 \
    -n logiandes --wait=false

sleep 5

kubectl get pods -n logiandes -o wide

echo "===== RECUPERACION BROKER 0 ====="

kubectl wait -n logiandes \
    --for=condition=Ready \
    pod/logiandes-rabbitmq-server-0 \
    --timeout=300s

date

kubectl get pods -n logiandes -o wide

echo "===== ESTADO FINAL DEL CLUSTER ====="

kubectl exec -n logiandes logiandes-rabbitmq-server-1 \
    -c rabbitmq -- rabbitmqctl cluster_status

echo "===== PRUEBA DE RESILIENCIA FINALIZADA ====="
