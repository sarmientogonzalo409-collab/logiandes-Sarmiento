#!/usr/bin/env bash

set -euo pipefail

rabbitctl() {
  kubectl exec -n logiandes \
    logiandes-rabbitmq-server-0 \
    -c rabbitmq -- rabbitmqctl "$@"
}

echo "Configurando permisos de pedidos"

rabbitctl set_permissions -p logiandes \
  svc_pedidos '^$' '^$' '^$'

echo "Configurando permisos de outbox"

rabbitctl set_permissions -p logiandes \
  svc_outbox \
  '^$' \
  '^logiandes\.(events|commands)$' \
  '^$'

for svc in rastreo facturacion notificaciones orquestador credito despacho; do

  echo "Configurando permisos de svc_${svc}"

  rabbitctl set_permissions -p logiandes \
    "svc_${svc}" \
    '^$' \
    '^logiandes\.(retry|dlx)$' \
    "^${svc}\.q$"

done

echo "Permisos configurados correctamente"
