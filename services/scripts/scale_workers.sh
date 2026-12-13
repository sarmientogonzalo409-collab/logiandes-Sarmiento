#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/../.."

source services/.venv/bin/activate

set -a
source data/.env
set +a

mkdir -p services/runtime/logs
mkdir -p services/runtime/pids

start_replica() {

    local svc="$1"
    local replica="$2"

    local name="${svc}-${replica}"
    local pidfile="services/runtime/pids/${name}.pid"

    if [ -f "$pidfile" ]; then

        local oldpid
        oldpid=$(cat "$pidfile")

        if ps -p "$oldpid" -o args= | grep -q "services[.]${svc}[.]worker"; then
            echo "$name ya esta activo"
            return
        fi

    fi

    nohup python -u -m "services.${svc}.worker" \
        >> "services/runtime/logs/${name}.log" \
        2>&1 < /dev/null &

    local pid=$!

    echo "$pid" > "$pidfile"

    echo "REPLICA INICIADA: $name PID=$pid"
}

start_replica orquestador 2
start_replica orquestador 3
start_replica orquestador 4
start_replica rastreo 2
start_replica credito 2

start_replica despacho 2
start_replica despacho 3

echo "ESCALAMIENTO FINALIZADO"
