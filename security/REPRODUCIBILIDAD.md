# Guia de reproducibilidad - LogiAndes Tarea 6

- Autor: Gonzalo Sarmiento
- Fecha: 2026-12-13
- Rama: tarea-6
- Tag de entrega previsto: entregable-6

## 1. Requisitos previos

- WSL con Ubuntu.
- Docker.
- Kubernetes Kind.
- kubectl.
- Istio 1.32.0.
- Python 3.14.
- Grafana k6.
- Infraestructura PostgreSQL Patroni de Tarea 3.
- Infraestructura RabbitMQ de Tarea 5.
- Certificados y credenciales generados localmente.

La reconstruccion depende de los componentes
implementados en las tareas anteriores.

## 2. Preparacion de imagenes

Desde la raiz del repositorio:

    docker build -t logiandes-services:6.0.2 .

    kind load docker-image logiandes-services:6.0.2 --name logiandes

    docker pull quay.io/keycloak/keycloak:26.8.2

    kind load docker-image quay.io/keycloak/keycloak:26.8.2 --name logiandes

    docker pull owasp/modsecurity-crs:nginx

    kind load docker-image owasp/modsecurity-crs:nginx --name logiandes

La etiqueta nginx del Gateway es mutable.
Para una reconstruccion exacta se debe utilizar
el digest registrado en la evidencia E612.

## 3. Infraestructura de datos

Iniciar PostgreSQL, Patroni y HAProxy siguiendo
la documentacion de las tareas anteriores.

Conectar el nodo Kind a la red privada
de aplicaciones cuando corresponda:

    docker network connect logiandes-app01 logiandes-control-plane

Verificar las direcciones privadas antes de
aplicar los manifiestos.

Crear una base de datos independiente keycloak
y un usuario propietario con el mismo nombre.

Aplicar la configuracion HBA documentada en:

    k8s/keycloak/patroni-hba.yaml

Validar que los permisos y direcciones IP
correspondan al entorno reconstruido.

HAProxy utiliza un timeout de 30 minutos
para conexiones PostgreSQL de escritura.

Keycloak utiliza un tiempo maximo de vida
de conexiones de 25 minutos.

## 4. Secretos y certificados

Los secretos no se incluyen en Git.

Se deben generar o recuperar de forma segura:

- postgres-credentials.
- keycloak-db-credentials.
- keycloak-admin-credentials.
- gateway-tls.
- rabbitmq-credito.
- rabbitmq-despacho.
- rabbitmq-facturacion.
- rabbitmq-notificaciones.
- rabbitmq-orquestador.
- rabbitmq-outbox.
- rabbitmq-rastreo.

Los secretos de RabbitMQ administrados por
el operador deben conservarse o regenerarse
mediante el procedimiento de Tarea 5.

La clave de postgres-credentials es APP_PASSWORD.

Los secretos de Keycloak utilizan la clave password.

Los secretos de cada consumidor RabbitMQ
utilizan el nombre servicio.password.

Crear los ConfigMaps postgres-ca y rabbitmq-ca
con las CA correspondientes al entorno actual.

Los certificados privados no deben publicarse.

El certificado del Gateway debe incluir
api.logiandes.local, localhost y 127.0.0.1
en sus nombres alternativos.

## 5. Instalacion de Istio

    istioctl install -f k8s/istio/install.yaml -y

Crear el namespace logiandes si no existe.

    kubectl create namespace logiandes --dry-run=client -o yaml | kubectl apply -f -

Aplicar las identidades y ConfigMaps:

    kubectl apply -f k8s/base/

Los certificados CA versionados deben
corresponder a los certificados utilizados
por PostgreSQL y RabbitMQ.

## 6. Despliegue de microservicios

    python security/scripts/generate_deployments.py

    kubectl apply -f k8s/apps/

## 7. Despliegue del Gateway

Crear previamente el Secret gateway-tls.

    kubectl apply -f k8s/gateway/serviceaccount.yaml

    kubectl apply -f k8s/gateway/configmap.yaml

    kubectl apply -f k8s/gateway/waf/configmap.yaml

    kubectl apply -f k8s/gateway/service.yaml

    kubectl apply -f k8s/gateway/deployment.yaml

## 8. Despliegue de Keycloak

Crear previamente los Secrets de administracion
y acceso a PostgreSQL.

    kubectl apply -f k8s/keycloak/serviceaccount.yaml

    kubectl apply -f k8s/keycloak/service.yaml

    kubectl apply -f k8s/keycloak/deployment.yaml

    kubectl rollout status deployment/keycloak -n logiandes

El archivo patroni-hba.yaml no es un recurso
Kubernetes y no debe aplicarse con kubectl.

## 9. Configuracion de Keycloak

Crear el realm logiandes.

Configuracion:

- Realm habilitado.
- Access Token Lifespan: 300 segundos.
- Registro publico deshabilitado.
- Proteccion contra fuerza bruta habilitada.
- SSL Required: external.

Crear los roles:

- cliente-corporativo.
- despachador.
- auditor.

Crear los clientes utilizando:

    security/keycloak/portal-client.json

    security/keycloak/integraciones-client.json

Incorporar en ambos clientes el mapper:

    security/keycloak/audience-mapper.json

El audience requerido por la API es logiandes-api.

Asignar al cliente integraciones y a su cuenta
de servicio el rol cliente-corporativo.

Los identificadores internos de clientes,
realm y roles se generan dinamicamente.

El archivo integraciones-role-scope.json
es una referencia de la implementacion original.
No reutilizar sus UUID en un realm nuevo.

Crear los usuarios de prueba:

- cliente1: cliente-corporativo.
- despachador1: despachador.
- auditor1: auditor.

Generar contrasenas nuevas y almacenarlas
localmente en security/keycloak/secrets/.

Recuperar el secreto del cliente integraciones
y almacenarlo en integraciones.secret.

Los archivos privados deben tener permisos 600.

No habilitar Direct Access Grants.

## 10. Politicas de seguridad Istio

    kubectl apply -f k8s/istio/peer-authentication.yaml

    kubectl apply -f k8s/istio/authorization-pedidos.yaml

    kubectl apply -f k8s/istio/authorization-keycloak.yaml

    kubectl apply -f k8s/istio/authorization-facturacion.yaml

    kubectl apply -f k8s/istio/destination-rule-pedidos.yaml

    kubectl apply -f k8s/istio/destination-rule-keycloak.yaml

    kubectl apply -f k8s/istio/destination-rule-facturacion.yaml

## 11. Acceso local

Configurar api.logiandes.local en /etc/hosts
con direccion 127.0.0.1.

En una consola independiente:

    kubectl port-forward -n logiandes svc/gateway 8443:8443 --address 127.0.0.1

La CA publica del Gateway debe estar disponible en:

    security/tls/gateway/ca.crt

## 12. Pruebas funcionales y de seguridad

Preparar el entorno Python:

    python -m venv services/.venv

    source services/.venv/bin/activate

    pip install -r services/requirements.txt

Ejecutar las pruebas:

    python security/tests/test_client_credentials.py

    python security/tests/test_jwt_signature.py

    python security/tests/test_saga_jwt.py

    python security/tests/test_portal_pkce.py auditor1

    python security/tests/test_auditor_rbac.py

    python security/tests/test_jwt_api.py

    python security/tests/test_waf_attacks.py

Algunas pruebas utilizan identificadores de pedidos
generados en el laboratorio original.

Para reconstrucciones nuevas deben sustituirse
por identificadores de pedidos confirmados.

Prueba de Rate Limiting:

    SSL_CERT_FILE="$PWD/security/tls/gateway/ca.crt" k6 run security/tests/test_rate_limit_final.js

## 13. RabbitMQ

Los microservicios utilizan el ClusterIP interno
de RabbitMQ y el puerto TLS 5671.

No se requiere el NodePort 30671 en Tarea 6.

El manifiesto NodePort se conserva exclusivamente
como referencia historica de Tarea 5.

## 14. Integridad de evidencias

    cd evidencias/tarea6

    sha256sum -c SHA256SUMS

## 15. Limitaciones de reproducibilidad

La guia documenta la reconstruccion manual
del entorno implementado.

No constituye un instalador automatizado
ni se ha validado una reconstruccion completa
desde un entorno vacio.

Las credenciales, certificados y UUID
deben generarse nuevamente.

La infraestructura depende de las tareas
anteriores y de los recursos locales de WSL.
