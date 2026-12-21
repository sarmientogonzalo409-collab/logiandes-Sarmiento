# Arquitectura integral - LogiAndes

## 1. Estilo arquitectonico

Arquitectura distribuida basada en microservicios,
comunicacion orientada a eventos y servicios
desplegados sobre Kubernetes.

## 2. Infraestructura

El entorno integrado utiliza WSL, Docker y Kind.

Kubernetes:
- Un nodo de control.
- Dos nodos de trabajo.
- Contexto kind-logiandes-final.
- Namespace logiandes.

## 3. Capa de presentacion y acceso

- Gateway Nginx HTTPS.
- ModSecurity y OWASP CRS.
- Rate limiting.
- Keycloak como proveedor de identidad.
- OAuth2 y OpenID Connect.
- JWT RS256.
- PKCE S256 para el cliente portal.

## 4. Capa de microservicios

| Servicio | Responsabilidad |
|---|---|
| Pedidos | Recepcion y consulta de pedidos |
| Outbox | Publicacion confiable de eventos |
| Orquestador | Coordinacion de la SAGA |
| Credito | Reserva y liberacion de credito |
| Despacho | Asignacion y liberacion de vehiculos |
| Facturacion API | Consulta de facturas |
| Facturacion Worker | Generacion de facturas |
| Rastreo | Registro de estados |
| Notificaciones | Generacion de notificaciones |

## 5. Consistencia distribuida

- SAGA mediante orquestacion.
- Transactional Outbox.
- Transactional Inbox.
- Consumidores idempotentes.
- Compensaciones de operaciones de negocio.
- Confirmaciones de publicacion RabbitMQ.

## 6. Mensajeria

RabbitMQ con tres nodos.

Topologia:
- 6 colas de negocio.
- 18 colas de reintentos.
- 6 colas DLQ.
- 30 colas Quorum.
- 5 exchanges.
- 43 bindings.
- 24 politicas.

Reintentos:
- 5 segundos.
- 30 segundos.
- 120 segundos.

Comunicacion AMQP mediante TLS.

## 7. Persistencia

PostgreSQL con tres nodos administrados mediante
Patroni y acceso mediante HAProxy.

Replicacion sincrona por quorum y seleccion
automatica de lider.

Las aplicaciones utilizan el esquema tarea5,
que contiene diez tablas de negocio y control.

## 8. Almacenamiento y criptografia

- MinIO independiente para repositorio 1.
- MinIO distribuido de cuatro nodos para repositorio 2.
- HAProxy para acceso S3 distribuido.
- KES para operaciones criptograficas.
- Vault como gestor de claves.
- Cifrado SSE-KMS.
- Politicas IAM diferenciadas.

## 9. Respaldo y recuperacion

pgBackRest con dos repositorios S3.

- Respaldos FULL.
- Respaldos DIFF.
- Archivado WAL.
- Cifrado AES-256-CBC.
- Restauracion aislada.
- Verificacion de integridad mediante hashes.

## 10. Zero Trust

- Istio mTLS STRICT.
- Excepcion de mTLS en el puerto HTTPS externo
  del Gateway.
- Identidades mediante ServiceAccounts.
- Politicas de autorizacion entre servicios.
- Validacion JWT en la aplicacion.
- RBAC para clientes corporativos y auditores.
- Proteccion WAF perimetral.

## 11. Escalabilidad

| Componente | Mecanismo | Minimo | Maximo |
|---|---|---:|---:|
| Pedidos | HPA | 2 | 3 |
| Facturacion Worker | KEDA | 0 | 2 |
| Notificaciones | KEDA | 0 | 2 |
| Rastreo | KEDA | 1 | 2 |

Los maximos representan limites configurados,
no necesariamente replicas alcanzadas durante
todas las pruebas.

## 12. Observabilidad

- Metrics Server.
- Prometheus.
- Prometheus Adapter.
- Grafana.
- Metricas Istio.
- Metricas RabbitMQ.
- 22 paneles de monitoreo.
- 25 consultas PromQL validadas.

## 13. Diagrama integral

Consultar:

../../diagramas/arquitectura-proyecto-final.mmd

## 14. Alcance

La arquitectura representa el laboratorio integrado,
no una infraestructura productiva desplegada
completamente en Azure.

Consultar LIMITACIONES.md y RESULTADOS.md
para conocer los resultados experimentales y
las restricciones del entorno.

## 15. Arquitectura C4 final

- [Nivel 1 - Contexto](../../diagramas/c4-contexto-final.mmd)
- [Nivel 2 - Contenedores](../../diagramas/c4-contenedores-final.mmd)
- [Nivel 3 - Despliegue](../../diagramas/c4-despliegue-final.mmd)

Los diagramas historicos de AWS y Azure se conservan
como evidencia de la evolucion arquitectonica.

El despliegue final representa el laboratorio local
sobre WSL, Docker y Kubernetes KIND.

La distribucion de workloads de Kubernetes es dinamica.
Los tres nodos locales no constituyen zonas de
disponibilidad independientes.

## 16. Observabilidad distribuida

- Loki: centralizacion de logs.
- Alloy: recoleccion de logs.
- Tempo: almacenamiento de trazas.
- OpenTelemetry: instrumentacion de microservicios 8.0.0.
- W3C Trace Context: propagacion HTTP y RabbitMQ.
- Prometheus: 20 reglas de registro y 10 alertas.
- Grafana: dashboard principal y dashboard SLO.

## 17. Arquitectura objetivo y alcance

Azure constituye la arquitectura cloud objetivo.

La infraestructura OpenTofu de las primeras tareas
se conserva en el directorio infra.

El laboratorio demuestra los componentes integrados,
pero no acredita un despliegue productivo multizona.

La integracion tributaria real con SRI y la captura GPS
desde dispositivos moviles no fueron validadas
como parte del laboratorio final.
