# Modelo de amenazas STRIDE inicial
## LogiAndes - Tarea 6

## 1. Alcance

El modelo analiza la arquitectura de LogiAndes
desplegada en Kubernetes Kind, incluyendo:

- API de Pedidos.
- Transactional Outbox.
- Orquestador SAGA.
- Servicios de credito y despacho.
- Rastreo, facturacion y notificaciones.
- RabbitMQ.
- PostgreSQL, Patroni y HAProxy.
- Futuro API Gateway y WAF.
- Futuro proveedor OIDC Keycloak.
- Futura malla de servicios Istio.

## 2. Estado inicial

Los ocho componentes de aplicacion se encuentran
desplegados en Kubernetes con ServiceAccounts
independientes.

PostgreSQL y RabbitMQ utilizan TLS 1.3.

Las credenciales se almacenan mediante Kubernetes
Secrets y los certificados CA mediante ConfigMaps.

La API interna todavia utiliza HTTP sin autenticacion
JWT. No se han implementado WAF, rate limiting,
mTLS de Istio ni politicas de autorizacion por identidad.

Evidencias de referencia: E604, E605, E606,
E607, E608, E609 y E610.

## 3. Limites de confianza

- LT01: Cliente externo hacia API Gateway.
- LT02: API Gateway hacia servicios internos.
- LT03: Comunicacion entre microservicios.
- LT04: Microservicios hacia RabbitMQ.
- LT05: Microservicios hacia PostgreSQL.
- LT06: Usuarios y servicios hacia Keycloak.
- LT07: Administracion del cluster Kubernetes.

## 4. Matriz inicial de amenazas

| ID | STRIDE | Amenaza | Riesgo inicial | Control previsto |
|---|---|---|---|---|
| S01 | Spoofing | Suplantacion de usuario | Alto | Keycloak y JWT |
| S02 | Spoofing | Suplantacion de microservicio | Alto | Istio mTLS STRICT |
| S03 | Spoofing | Uso de token alterado o expirado | Alto | Firma JWKS y validacion JWT |
| T01 | Tampering | Inyeccion SQL en solicitudes | Alto | OWASP CRS y consultas parametrizadas |
| T02 | Tampering | Inyeccion XSS | Alto | OWASP CRS |
| T03 | Tampering | Manipulacion de trafico interno | Alto | mTLS |
| T04 | Tampering | Alteracion de eventos RabbitMQ | Medio | TLS y permisos por servicio |
| R01 | Repudiation | Negacion de operaciones | Medio | Auditoria y registros |
| R02 | Repudiation | Falta de trazabilidad de eventos | Medio | Outbox, Inbox y message_id |
| I01 | Information Disclosure | Intercepcion de trafico | Alto | TLS y mTLS |
| I02 | Information Disclosure | Exposicion de credenciales | Alto | Secrets y control de acceso |
| I03 | Information Disclosure | Consulta de datos no autorizados | Alto | JWT y autorizacion |
| D01 | Denial of Service | Rafagas HTTP desde una IP | Alto | Rate limiting HTTP 429 |
| D02 | Denial of Service | Agotamiento de recursos | Alto | Limites CPU y memoria |
| E01 | Elevation of Privilege | Auditor ejecutando escritura | Alto | RBAC mediante roles JWT |
| E02 | Elevation of Privilege | Servicio invocando otro sin permiso | Alto | Istio AuthorizationPolicy |
| E03 | Elevation of Privilege | Acceso directo evitando el gateway | Alto | mTLS y autorizacion |
| E04 | Elevation of Privilege | Contenedor con privilegios excesivos | Medio | Usuario no root y capabilities |

## 5. Metodologia

La valoracion inicial es cualitativa.

- Alto: impacto significativo y posibilidad de explotacion.
- Medio: impacto relevante con controles parciales.
- Bajo: exposicion limitada y controles efectivos.

Los riesgos residuales se determinaran despues de
ejecutar las pruebas de seguridad.

## 6. Limitaciones

- Kubernetes Kind utiliza un unico nodo.
- PostgreSQL se encuentra fuera de Kubernetes.
- Los servicios comparten una cuenta de aplicacion
  de PostgreSQL.
- Los Secrets no garantizan por si solos cifrado
  en reposo.
- RabbitMQ mantiene autenticacion y TLS propios.
- El WAF y la malla de servicios aun no estan activos.
- Existe un NodePort de RabbitMQ heredado de Tarea 5,
  cuya necesidad debe revisarse.

