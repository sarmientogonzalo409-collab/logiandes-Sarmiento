# Manual de despliegue - LogiAndes

## 1. Objetivo

Documentar la secuencia de implementacion de la
arquitectura integrada del proyecto final.

El procedimiento corresponde al laboratorio academico
ejecutado sobre WSL, Docker y Kubernetes Kind.

## 2. Requisitos

- WSL con Ubuntu.
- Docker y Docker Compose.
- Kubernetes Kind.
- kubectl.
- Helm.
- istioctl.
- Python 3.
- GNU Make 4.4.1.
- Git.
- Gitleaks.
- Certificados TLS y credenciales generados localmente.

## 3. Preparacion del entorno

Repositorio:

~/proyectos/logiandes-entrega

Rama:

proyecto-final

Contexto Kubernetes:

kind-logiandes-final

Namespace:

logiandes

Los secretos deben generarse y configurarse localmente.
No forman parte de los archivos publicables.

## 4. Capa de datos PostgreSQL

Revisar los siguientes archivos:

- data/compose.yaml
- data/compose.postgres.yaml
- data/compose.haproxy.yaml
- data/compose.pgbackrest.yaml
- data/patroni/patroni.yml
- data/patroni/security.yml
- data/patroni/archive.yml

Secuencia:

1. Preparar la red de datos.
2. Configurar certificados y credenciales.
3. Desplegar los tres nodos PostgreSQL.
4. Configurar Patroni.
5. Configurar replicacion sincrona por quorum.
6. Configurar HAProxy.
7. Verificar el lider y las replicas.
8. Inicializar los esquemas de aplicacion.

Esquema de microservicios:

services/sql/001_init_tarea5.sql

## 5. Almacenamiento seguro

Archivos principales:

- storage/compose.yaml
- storage/compose.vault.yaml
- storage/compose.kes.yaml
- storage/compose.kms.yaml
- storage/compose.haproxy.yaml

Scripts:

- storage/scripts/generate_tls.sh
- storage/scripts/configure_vault.sh
- storage/scripts/unseal_vault.sh
- storage/scripts/configure_kes.sh
- storage/scripts/create_iam_users.sh
- storage/scripts/create_iam_aliases.sh

Secuencia:

1. Generar certificados.
2. Desplegar Vault.
3. Inicializar Vault en instalaciones nuevas.
4. Desbloquear Vault cuando corresponda.
5. Configurar AppRole y politicas.
6. Configurar KES.
7. Desplegar MinIO distribuido.
8. Configurar HAProxy S3.
9. Configurar usuarios y permisos.
10. Verificar cifrado SSE-KMS.

No reinicializar una instancia Vault existente.

## 6. Respaldos PostgreSQL

Archivos:

- data/compose.backup.yaml
- data/compose.repo2.yaml
- data/pgbackrest/pgbackrest.conf
- data/pgbackrest/pgbackrest-tarea4.conf
- data/scripts/backup.sh

Configurar:

- Repositorio 1 en MinIO independiente.
- Repositorio 2 en MinIO distribuido.
- Cifrado AES-256-CBC.
- Archivado WAL.
- Respaldos FULL y DIFF.
- Politicas de retencion.
- Automatizacion mediante cron.

La restauracion debe realizarse en un entorno aislado
cuando el objetivo sea comprobar integridad.

## 7. Kubernetes

Archivo de configuracion:

k8s/cluster/kind-final.yaml

Para una instalacion nueva:

kind create cluster \
--name logiandes-final \
--config k8s/cluster/kind-final.yaml

Validar:

kubectl --context kind-logiandes-final get nodes

No recrear un cluster existente que contenga datos.

## 8. RabbitMQ

Archivos:

- messaging/k8s/namespace.yaml
- messaging/k8s/cert-manager.yaml
- messaging/k8s/cluster-operator.yaml
- messaging/k8s/storageclass-final.yaml
- messaging/k8s/rabbitmq-tls.yaml
- messaging/k8s/rabbitmq-cluster-final.yaml

Secuencia:

1. Crear namespace.
2. Instalar cert-manager.
3. Instalar RabbitMQ Cluster Operator.
4. Configurar almacenamiento persistente.
5. Configurar TLS.
6. Desplegar tres replicas RabbitMQ.
7. Crear usuarios y permisos.
8. Importar definiciones de mensajeria.
9. Validar las treinta colas Quorum.
10. Verificar politicas Retry y DLQ.

Scripts y definiciones:

- messaging/scripts/create_users.sh
- messaging/scripts/set_permissions.sh
- messaging/scripts/generate_definitions.py
- messaging/definitions/definitions.json

## 9. Istio y seguridad

Archivos:

- k8s/istio/install.yaml
- k8s/istio/peer-authentication.yaml
- k8s/istio/authorization-pedidos.yaml
- k8s/istio/authorization-facturacion.yaml
- k8s/istio/authorization-facturacion-worker.yaml
- k8s/istio/authorization-keycloak.yaml

Configurar DestinationRules y ServiceAccounts.

Verificar mTLS y las politicas de autorizacion
entre los servicios.

## 10. Keycloak

Archivos:

- k8s/keycloak/deployment.yaml
- k8s/keycloak/service.yaml
- k8s/keycloak/serviceaccount.yaml

Configurar:

- Realm logiandes.
- Cliente integraciones.
- Cliente portal.
- Roles de acceso.
- Audience logiandes-api.
- OAuth2 Client Credentials.
- Authorization Code con PKCE S256.
- Certificados y secretos correspondientes.

## 11. Microservicios

Preparar la imagen:

logiandes-services:8.0.0

Cargar la imagen en los tres nodos Kind.

Generador de deployments:

security/scripts/generate_deployments.py

Componentes:

- Pedidos.
- Outbox.
- Orquestador.
- Credito.
- Despacho.
- Facturacion API.
- Facturacion Worker.
- Rastreo.
- Notificaciones.

Configurar previamente:

- ServiceAccounts.
- Credenciales PostgreSQL.
- Credenciales RabbitMQ.
- Certificados CA.
- Configuracion JWT.
- Conectividad con la capa de datos.

## 12. Gateway HTTPS y WAF

Archivos:

- k8s/gateway/configmap.yaml
- k8s/gateway/deployment.yaml
- k8s/gateway/service.yaml
- k8s/gateway/serviceaccount.yaml
- k8s/gateway/waf/configmap.yaml

Configurar:

- TLS HTTPS.
- Nginx.
- ModSecurity.
- OWASP Core Rule Set.
- Rate limiting.
- Enrutamiento hacia Pedidos y Keycloak.

## 13. Observabilidad

Versiones de charts utilizadas:

- Metrics Server: 3.14.0
- Kube Prometheus Stack: 96.8.2
- Prometheus Adapter: 5.5.0
- KEDA: 2.21.2
- Loki: 7.7.0
- Tempo: 1.24.4
- Alloy: 1.17.0

Archivos:

- scaling/metrics-server-values.yaml
- scaling/prometheus-values.yaml
- scaling/prometheus-adapter-values.yaml
- scaling/istio-podmonitor.yaml
- scaling/rabbitmq-servicemonitor.yaml
- scaling/proyecto-final/prometheus-overrides.yaml
- scaling/proyecto-final/rabbitmq-monitoring-ca.yaml

Dashboard:

scaling/proyecto-final/grafana/logiandes-dashboard-configmap.yaml

## 14. Escalabilidad

Archivos:

- scaling/hpa-pedidos.yaml
- scaling/keda-values.yaml
- scaling/keda-rabbitmq-trigger-auth.yaml
- scaling/keda-facturacion-worker.yaml
- scaling/keda-notificaciones.yaml
- scaling/keda-rastreo.yaml

Verificar:

- API de metricas.
- HPA.
- ScaledObjects.
- Conectividad TLS con RabbitMQ.
- Scale-to-Zero.
- Recuperacion de consumidores.

## 15. Validacion final

kubectl --context kind-logiandes-final get nodes

kubectl --context kind-logiandes-final \
-n logiandes get deployments

kubectl --context kind-logiandes-final \
-n logiandes get pods

kubectl --context kind-logiandes-final \
-n logiandes get hpa,scaledobjects

Consultar MANUAL-OPERACION.md para las pruebas
de conectividad y validacion funcional.

## 16. Alcance de reproducibilidad

Este documento describe la secuencia de despliegue
y los artefactos empleados durante el laboratorio.

La instalacion desde cero requiere configurar
secretos, certificados, redes y dependencias.

No se ha ejecutado una reinstalacion completa
desde un repositorio limpio durante el cierre final.


## 17. Automatizacion mediante Makefile

Comandos disponibles:

- make help
- make validate
- make build
- make load
- make generate
- make migrate
- make deploy
- make observability
- make status
- make test

Preparar previamente infraestructura, certificados,
secretos, PostgreSQL, RabbitMQ, Istio y Keycloak.

La migracion SQL 002 debe ejecutarse sobre el primario
PostgreSQL vigente antes de desplegar la version 8.0.0.

Archivo de migracion:

observability/tracing/migrations/002_outbox_trace_context.sql

El esquema 001 incluye trace_context para instalaciones nuevas.

El comando make migrate referencia PG3.
Verificar el primario antes de ejecutarlo.

## 18. Observabilidad integral

- observability/loki/values.yaml
- observability/tempo/values.yaml
- observability/alloy/values.yaml
- observability/grafana/loki-datasource.yaml
- observability/grafana/tempo-datasource.yaml
- observability/alerts/logiandes-slo.json
- observability/grafana/logiandes-slo-configmap.json
- observability/runbooks/SLO-ALERTAS.md

Instalar previamente los charts correspondientes.

La imagen 8.0.0 incorpora OpenTelemetry y propagacion
W3C Trace Context mediante HTTP, Outbox y RabbitMQ.

## 19. Acceso y pruebas funcionales

Gateway local:

    kubectl --context kind-logiandes-final -n logiandes port-forward svc/gateway 18443:8443 --address 127.0.0.1

Configurar api.logiandes.local en el archivo hosts.
Disponer de certificados y credenciales locales.

El issuer JWT conserva el puerto canonico 8443.

Ejecutar:

    make test

Grafana:

    kubectl --context kind-logiandes-final -n monitoring port-forward svc/monitoring-grafana 13000:80 --address 127.0.0.1

Dashboard principal:

http://localhost:13000/d/logiandes-proyecto-final/

Dashboard SLO:

http://localhost:13000/d/logiandes-slo/

## 20. Rendimiento y FinOps

Ejecutar:

    python3 docs/finops/calculate_costs.py

Resultados:

- docs/finops/escenarios-costos.csv
- E1127: rendimiento SQL.
- E1128: percentiles SQL.
- E1129: recursos Kubernetes.
- E1130: modelo FinOps.

Los costos son referenciales y no corresponden
a facturacion real de infraestructura cloud.

## 21. Validacion de reproducibilidad

E1133: regeneracion de nueve manifiestos version 8.0.0.
E1134: validacion del Makefile y simulacion de comandos.

No se ha ejecutado un despliegue completo desde cero
ni medido su tiempo total.

No eliminar globalmente contenedores, volumenes o clusters.
