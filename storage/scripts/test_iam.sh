#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

PASS=0
FAIL=0

RUN_ID="$(date -u +%Y%m%dT%H%M%SZ)"
PREFIX="pruebas-iam/$RUN_ID"

mc() {
    bash scripts/mc.sh "$@"
}

upload() {
    local file="$1"
    local target="$2"

    docker run --rm -i \
        --network logiandes-data \
        -v "$PWD/secrets/mc-config:/root/.mc" \
        logiandes/minio-mc:1.0 \
        pipe "$target" < "$file"
}

allowed() {
    local description="$1"
    shift

    echo "===== $description ====="

    if "$@"; then
        echo "PASS: Acceso permitido"
        PASS=$((PASS+1))
    else
        echo "FAIL: Operacion permitida fallo"
        FAIL=$((FAIL+1))
    fi

    echo
}

denied() {
    local description="$1"
    shift
    local output

    echo "===== $description ====="

    if output=$("$@" 2>&1); then
        echo "$output"
        echo "FAIL: Acceso permitido indebidamente"
        FAIL=$((FAIL+1))
    else
        echo "$output"

        if grep -Eiq 'AccessDenied|Access Denied|not authorized|permission denied|Access is denied|Insufficient permissions' <<< "$output"; then
            echo "PASS: Acceso denegado correctamente"
            PASS=$((PASS+1))
        else
            echo "FAIL: Error distinto de acceso denegado"
            FAIL=$((FAIL+1))
        fi
    fi

    echo
}

echo "LOGIANDES - TAREA 4"
echo "PRUEBAS DE MINIMO PRIVILEGIO"
date -Iseconds
echo "Identificador: $RUN_ID"
echo

echo "===== CUENTA PG-BACKREST ====="

allowed "PG01 - Escritura en bucket propio" \
    upload secrets/pruebas-iam/respaldo.txt \
    "pgbackrest/pg-backups/$PREFIX/respaldo.txt"

allowed "PG02 - Lectura en bucket propio" \
    mc cat "pgbackrest/pg-backups/$PREFIX/respaldo.txt"

denied "PG03 - Eliminacion de respaldo de prueba" \
    mc rm "pgbackrest/pg-backups/$PREFIX/respaldo.txt"

denied "PG04 - Acceso a documentos" \
    mc ls pgbackrest/documentos

denied "PG05 - Acceso a evidencias" \
    mc ls pgbackrest/evidencias

echo "===== CUENTA DOCUMENTOS ====="

allowed "DOC01 - Escritura en bucket propio" \
    upload secrets/pruebas-iam/documento.txt \
    "documentos/documentos/$PREFIX/documento.txt"

allowed "DOC02 - Lectura en bucket propio" \
    mc cat "documentos/documentos/$PREFIX/documento.txt"

denied "DOC03 - Acceso a respaldos" \
    mc ls documentos/pg-backups

denied "DOC04 - Acceso a evidencias" \
    mc ls documentos/evidencias

echo "===== CUENTA EVIDENCIAS ====="

allowed "EVI01 - Escritura en bucket propio" \
    upload secrets/pruebas-iam/evidencia.txt \
    "evidencias/evidencias/$PREFIX/evidencia.txt"

allowed "EVI02 - Lectura en bucket propio" \
    mc cat "evidencias/evidencias/$PREFIX/evidencia.txt"

denied "EVI03 - Acceso a respaldos" \
    mc ls evidencias/pg-backups

denied "EVI04 - Acceso a documentos" \
    mc ls evidencias/documentos

echo "===== CUENTA AUDITORIA ====="

allowed "AUD01 - Lectura de respaldos" \
    mc cat "auditoria/pg-backups/$PREFIX/respaldo.txt"

allowed "AUD02 - Lectura de documentos" \
    mc cat "auditoria/documentos/$PREFIX/documento.txt"

allowed "AUD03 - Lectura de evidencias" \
    mc cat "auditoria/evidencias/$PREFIX/evidencia.txt"

denied "AUD04 - Escritura de documentos" \
    upload secrets/pruebas-iam/documento.txt \
    "auditoria/documentos/$PREFIX/no-autorizado.txt"

denied "AUD05 - Eliminacion de documentos" \
    mc rm "auditoria/documentos/$PREFIX/documento.txt"

echo "======================================"
echo "RESULTADOS FINALES"
echo "Pruebas exitosas: $PASS"
echo "Pruebas fallidas: $FAIL"
echo "Total de pruebas: $((PASS+FAIL))"
echo "======================================"

if [ "$FAIL" -ne 0 ]; then
    exit 1
fi
