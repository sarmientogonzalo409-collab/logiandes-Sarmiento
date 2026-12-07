#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

verify_object() {

    local version="$1"
    local filename="$2"
    local expected_key="$3"

    local object="documentos/documentos/pruebas-sse/$version/$filename"
    local original="secrets/pruebas-sse/$filename"
    local recovered="secrets/pruebas-sse/rotacion-$filename"

    echo "======================================"
    echo "OBJETO: $filename"
    echo "CLAVE ESPERADA: $expected_key"
    echo "======================================"

    metadata=$(bash scripts/mc.sh stat "$object")

    printf '%s\n' "$metadata"

    if ! grep -Fq "SSE-KMS (arn:aws:kms:$expected_key)" \
        <<< "$metadata"
    then
        echo "ERROR: Cifrado o clave KMS incorrectos"
        return 1
    fi

    echo "OK: Clave KMS correcta"

    bash scripts/mc.sh cat "$object" > "$recovered"

    echo "===== VALIDACION SHA-256 ====="

    sha256sum "$original"
    sha256sum "$recovered"

    cmp "$original" "$recovered"

    echo "OK: Objeto recuperado sin alteraciones"
    echo
}

echo "LOGIANDES - TAREA 4"
echo "PRUEBA DE ROTACION DE CLAVES KMS"
date -Iseconds

verify_object v1 documentos.bin clave-documentos-1

verify_object v2 documentos-v2.bin clave-documentos-2

echo "======================================"
echo "RESULTADO: ROTACION DE CLAVES EXITOSA"
echo "Objeto anterior recuperable: OK"
echo "Objeto nuevo recuperable: OK"
echo "Integridad de ambos objetos: OK"
echo "======================================"
