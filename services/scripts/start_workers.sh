#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/../.."

source services/.venv/bin/activate

set -a
source data/.env
set +a

mkdir -p services/runtime/logs
mkdir -p services/runtime/pids

for svc in facturacion notificaciones credito despacho orquestador; do

    if pgrep -u "$(id -u)" -f "python -u -m services[.]${svc}[.]worker" > /dev/null; then
        echo "$svc ya se encuentra activo"
        continue
    fi

    nohup python -u -m "services.${svc}.worker" \
        >> "services/runtime/logs/${svc}.log" \
        2>&1 < /dev/null &

    pid=$!

    echo "$pid" > "services/runtime/pids/${svc}.pid"

    echo "INICIADO: $svc PID=$pid"

done

echo "INICIO DE SERVICIOS FINALIZADO"
