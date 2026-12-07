#!/usr/bin/env bash

set -euo pipefail
umask 077

cd "$(dirname "$0")/.."

mkdir -p secrets/iam

chmod 700 secrets/iam

for service in pgbackrest documentos evidencias auditoria
do
    user="svc-$service"
    policy="logiandes-$service"
    credentials="secrets/iam/$service.env"

    if [ ! -e "$credentials" ]; then
        {
            printf 'ACCESS_KEY=%s\n' "$user"
            printf 'SECRET_KEY=%s\n' "$(openssl rand -hex 24)"
        } > "$credentials"
    fi

    chmod 600 "$credentials"

    source "$credentials"

    echo "===== CONFIGURANDO $user ====="

    if ! bash scripts/mc.sh admin user info \
        storage "$ACCESS_KEY" > /dev/null 2>&1
    then
        bash scripts/mc.sh admin user add \
            storage "$ACCESS_KEY" "$SECRET_KEY" > /dev/null
    fi

    bash scripts/mc.sh admin policy attach \
        storage "$policy" --user "$ACCESS_KEY"

    echo "OK: $user configurado"

    unset ACCESS_KEY SECRET_KEY
done
