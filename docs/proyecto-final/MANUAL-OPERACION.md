# Manual de operacion - LogiAndes

## 1. Entorno

Repositorio:

~/proyectos/logiandes-entrega

Contexto Kubernetes:

kind-logiandes-final

Namespace principal:

logiandes

## 2. Verificar Kubernetes

kubectl --context kind-logiandes-final get nodes

kubectl --context kind-logiandes-final get pods -A

kubectl --context kind-logiandes-final \
-n logiandes get deployments

## 3. Verificar escalabilidad

kubectl --context kind-logiandes-final \
-n logiandes get hpa

kubectl --context kind-logiandes-final \
-n logiandes get scaledobjects

kubectl --context kind-logiandes-final top nodes

kubectl --context kind-logiandes-final \
-n logiandes top pods

## 4. Verificar Istio

istioctl proxy-status \
--context kind-logiandes-final

kubectl --context kind-logiandes-final \
-n logiandes get peerauthentication

kubectl --context kind-logiandes-final \
-n logiandes get authorizationpolicy

## 5. Verificar RabbitMQ

kubectl --context kind-logiandes-final \
-n logiandes exec logiandes-rabbitmq-server-0 -- \
rabbitmqctl cluster_status

kubectl --context kind-logiandes-final \
-n logiandes exec logiandes-rabbitmq-server-0 -- \
rabbitmqctl list_queues -p logiandes \
name type messages_ready messages_unacknowledged consumers

## 6. Verificar PostgreSQL y almacenamiento

docker ps --format \
'table {{.Names}}\t{{.Status}}\t{{.Ports}}'

Identificar el lider Patroni antes de ejecutar
operaciones de respaldo o mantenimiento.

## 7. Acceso al Gateway

Ejecutar en una terminal independiente:

kubectl --context kind-logiandes-final \
-n logiandes port-forward svc/gateway \
18443:8443 --address 127.0.0.1

Verificar HTTPS desde otra terminal:

curl --noproxy '*' \
--cacert security/tls/gateway/ca.crt \
--connect-to api.logiandes.local:8443:127.0.0.1:18443 \
https://api.logiandes.local:8443/api/health

## 8. Observabilidad

Prometheus:

http://localhost:19090

Grafana:

http://localhost:13000

Dashboard:

http://localhost:13000/d/logiandes-proyecto-final/

Verificar previamente los port-forward
correspondientes.

## 9. Validacion integral

Desde el directorio principal del repositorio:

export NO_PROXY=localhost,127.0.0.1,api.logiandes.local

export no_proxy=$NO_PROXY

python3 \
security/tests/proyecto-final/test_client_credentials_final.py

python3 \
security/tests/proyecto-final/test_saga_integral_final.py

La prueba genera pedidos sinteticos y modifica
el estado de los datos del laboratorio.

## 10. Consideraciones operativas

- No eliminar volumenes persistentes.
- No eliminar colas Quorum.
- No purgar mensajes DLQ sin autorizacion.
- No publicar credenciales ni tokens.
- Verificar el contexto Kubernetes antes de operar.
- Conservar evidencias de cambios y mantenimiento.
- Verificar respaldos antes de tareas destructivas.
- Mantener las claves de recuperacion Vault protegidas.
