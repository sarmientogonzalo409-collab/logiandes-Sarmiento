#!/usr/bin/env bash

set -euo pipefail
umask 077

cd "$(dirname "$0")/.."

TLS_DIR="tls"

if [ -e "$TLS_DIR/ca/ca.key" ] || [ -e "$TLS_DIR/ca/ca.crt" ]; then
    echo "La CA ya existe. No se sobrescribira."
    exit 1
fi

mkdir -p "$TLS_DIR/ca"

echo "===== GENERANDO AUTORIDAD CERTIFICADORA ====="

openssl genrsa \
    -out "$TLS_DIR/ca/ca.key" 4096

openssl req -x509 -new -sha256 \
    -key "$TLS_DIR/ca/ca.key" \
    -days 3650 \
    -subj "/C=EC/O=LogiAndes/CN=LogiAndes Storage CA" \
    -addext "basicConstraints=critical,CA:TRUE,pathlen:0" \
    -addext "keyUsage=critical,keyCertSign,cRLSign" \
    -out "$TLS_DIR/ca/ca.crt"

generate_cert() {

    local name="$1"
    local san="$2"
    local usage="$3"
    local dir="$TLS_DIR/$name"

    mkdir -p "$dir"

    echo "Generando certificado: $name"

    openssl genrsa \
        -out "$dir/private.key" 2048

    openssl req -new \
        -key "$dir/private.key" \
        -subj "/C=EC/O=LogiAndes/CN=$name" \
        -out "$dir/request.csr"

    cat > "$dir/extensions.cnf" <<EXT
basicConstraints=critical,CA:FALSE
keyUsage=critical,digitalSignature,keyEncipherment
extendedKeyUsage=$usage
subjectAltName=$san
subjectKeyIdentifier=hash
authorityKeyIdentifier=keyid,issuer
EXT

    openssl x509 -req \
        -in "$dir/request.csr" \
        -CA "$TLS_DIR/ca/ca.crt" \
        -CAkey "$TLS_DIR/ca/ca.key" \
        -CAcreateserial \
        -out "$dir/public.crt" \
        -days 365 \
        -sha256 \
        -extfile "$dir/extensions.cnf"

    mkdir -p "$dir/CAs"

    cp "$TLS_DIR/ca/ca.crt" \
       "$dir/CAs/ca.crt"

    chmod 600 "$dir/private.key"
    chmod 644 "$dir/public.crt"
    chmod 644 "$dir/CAs/ca.crt"

    rm "$dir/request.csr"

    openssl verify \
        -CAfile "$TLS_DIR/ca/ca.crt" \
        "$dir/public.crt"
}

echo "===== CERTIFICADOS MINIO ====="

for i in 1 2 3 4; do

    ip="10.0.21.$((40+i))"

    generate_cert \
        "minio$i" \
        "DNS:minio$i,DNS:s3-storage,IP:$ip,IP:10.0.21.45" \
        "serverAuth"

done

echo "===== CERTIFICADO VAULT ====="

generate_cert \
    "vault" \
    "DNS:vault,IP:10.0.21.50,DNS:localhost,IP:127.0.0.1" \
    "serverAuth"

echo "===== CERTIFICADO KES ====="

generate_cert \
    "kes" \
    "DNS:kes,IP:10.0.21.51" \
    "serverAuth"

echo "===== IDENTIDAD MINIO PARA KES ====="

generate_cert \
    "minio-kes-client" \
    "DNS:minio-kes-client" \
    "clientAuth"

echo "===== IDENTIDAD ADMINISTRATIVA KES ====="

generate_cert \
    "kes-admin" \
    "DNS:kes-admin" \
    "clientAuth"

echo "===== CERTIFICADOS GENERADOS ====="
