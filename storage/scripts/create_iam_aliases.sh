#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

for service in pgbackrest documentos evidencias auditoria
do
    echo "===== CONFIGURANDO ALIAS $service ====="

    docker run --rm \
        --network logiandes-data \
        --env-file "secrets/iam/$service.env" \
        -e SERVICE="$service" \
        -v "$PWD/secrets/mc-config:/root/.mc" \
        --entrypoint /bin/sh \
        logiandes/minio-mc:1.0 \
        -c 'mc alias set "$SERVICE" \
            https://s3-storage:9000 \
            "$ACCESS_KEY" "$SECRET_KEY"'
done
