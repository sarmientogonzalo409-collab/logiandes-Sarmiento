#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/../.."

rabbitctl() {
  kubectl exec -n logiandes \
    logiandes-rabbitmq-server-0 \
    -c rabbitmq -- rabbitmqctl "$@"
}

for svc in pedidos outbox rastreo facturacion notificaciones orquestador credito despacho; do

  password=$(<"messaging/secrets/${svc}.password")

  echo "Configurando usuario svc_${svc}"

  if rabbitctl list_users --silent | awk '{print $1}' | grep -Fxq "svc_${svc}"; then
    rabbitctl change_password "svc_${svc}" "$password"
  else
    rabbitctl add_user "svc_${svc}" "$password"
  fi

  unset password

done

echo "Usuarios configurados correctamente"
