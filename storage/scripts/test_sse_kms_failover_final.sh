#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

PREFIX="proyecto-final/failover-sse-$(date +%Y%m%d-%H%M%S)"

test_bucket() {

    local service="$1"
    local bucket="$2"
    local domain="$3"
    local key="$4"

    local original="secrets/pruebas-sse/$domain.bin"
    local recovered="secrets/pruebas-sse/$domain-failover-recuperado.bin"
    local object="$service/$bucket/$PREFIX/$domain.bin"

    echo "======================================"
    echo "BUCKET: $bucket"
    echo "CLAVE ESPERADA: $key"
    echo "======================================"

    echo "===== CARGA DEL OBJETO ====="

    docker run --rm -i \
        --network logiandes-data \
        -v "$PWD/secrets/mc-config:/root/.mc" \
        logiandes/minio-mc:1.0 \
        pipe "$object" < "$original"

    echo "===== METADATOS DEL OBJETO ====="

    metadata=$(bash scripts/mc.sh stat "$object")

    printf '%s\n' "$metadata"

    if ! grep -qi 'SSE-KMS' <<< "$metadata"; then
        echo "ERROR: Cifrado SSE-KMS no identificado"
        return 1
    fi

    if ! grep -Fq "SSE-KMS (arn:aws:kms:$key)" <<< "$metadata"; then
        echo "ERROR: Clave KMS esperada no identificada"
        return 1
    fi

    echo "OK: Cifrado SSE-KMS confirmado"
    echo "OK: Clave KMS correcta"

    echo "===== RECUPERACION DEL OBJETO ====="

    bash scripts/mc.sh cat "$object" > "$recovered"

    echo "===== VALIDACION SHA-256 ====="

    sha256sum "$original"
    sha256sum "$recovered"

    cmp "$original" "$recovered"

    echo "OK: Integridad del objeto recuperado"
    echo
}

test_bucket pgbackrest pg-backups \
    pgbackups clave-pgbackups-1

test_bucket documentos documentos \
    documentos clave-documentos-2

test_bucket evidencias evidencias \
    evidencias clave-evidencias-1

echo "======================================"
echo "RESULTADO: 3/3 BUCKETS SSE-KMS VALIDADOS"
echo "======================================"
