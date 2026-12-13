# Modelo de amenazas STRIDE final
## LogiAndes - Tarea 6

- Responsable: Gonzalo Sarmiento
- Fecha: 2026-12-13
- Ambiente: Laboratorio Kubernetes Kind

## 1. Objetivo

Evaluar los controles de seguridad implementados
sobre las amenazas identificadas en el modelo
STRIDE inicial de LogiAndes.

## 2. Controles implementados

- Nginx Gateway con HTTPS.
- ModSecurity y OWASP CRS PL1.
- Rate limiting por direccion IP.
- Istio con mTLS STRICT.
- ServiceAccounts independientes.
- AuthorizationPolicy por identidad.
- Keycloak con PostgreSQL persistente.
- OAuth2 Authorization Code con PKCE S256.
- OAuth2 Client Credentials.
- Validacion JWT RS256 mediante JWKS.
- Autorizacion RBAC.
- TLS en PostgreSQL y RabbitMQ.
- Contenedores no root.
- Limites de CPU y memoria.

## 3. Matriz final de amenazas

| ID | Amenaza | Inicial | Control implementado | Evidencia | Residual |
|---|---|---|---|---|---|
| S01 | Suplantacion de usuario | Alto | Keycloak, PKCE y JWT | E642, E650 | Medio |
| S02 | Suplantacion de microservicio | Alto | Istio mTLS e identidad SPIFFE | E626, E633 | Bajo |
| S03 | Token alterado o expirado | Alto | RS256, JWKS, issuer, audience y exp | E643, E645, E648 | Bajo |
| T01 | Inyeccion SQL | Alto | OWASP CRS y SQL parametrizado | E619, E620, E655 | Bajo |
| T02 | Inyeccion XSS | Alto | OWASP CRS PL1 | E619, E620, E655 | Medio |
| T03 | Manipulacion de trafico interno | Alto | Istio mTLS STRICT | E626, E646 | Bajo |
| T04 | Alteracion de eventos RabbitMQ | Medio | AMQPS y permisos individuales | E606, E628 | Medio |
| R01 | Negacion de operaciones | Medio | Registros de autenticacion y autorizacion | E645, E651 | Medio |
| R02 | Falta de trazabilidad de eventos | Medio | Outbox, Inbox y message_id | E610, E660 | Bajo |
| I01 | Intercepcion de trafico | Alto | HTTPS, TLS y mTLS | E606, E626, E646 | Bajo |
| I02 | Exposicion de credenciales | Alto | Kubernetes Secrets y exclusiones Git | E605 | Medio |
| I03 | Consulta de datos no autorizados | Alto | JWT y RBAC | E651 | Medio |
| D01 | Rafagas HTTP desde una IP | Alto | Rate limiting 50 req/s y HTTP 429 | E621, E658 | Medio |
| D02 | Agotamiento de recursos | Alto | Limites CPU y memoria | E657 | Medio |
| E01 | Auditor ejecutando escritura | Alto | RBAC y validacion del rol | E651, E652 | Bajo |
| E02 | Servicio invocando otro sin permiso | Alto | Istio AuthorizationPolicy | E632, E634 | Bajo |
| E03 | Acceso directo evitando gateway | Alto | mTLS y politicas de identidad | E629, E633 | Bajo |
| E04 | Contenedor con privilegios excesivos | Medio | Non-root, seccomp y capabilities | E602, E605 | Bajo |

## 4. Valoracion residual

La valoracion es cualitativa y conserva los
criterios definidos en el STRIDE inicial.

- Alto: impacto significativo y exposicion relevante.
- Medio: existen controles, pero permanecen limitaciones.
- Bajo: exposicion reducida en los escenarios evaluados.

Los niveles residuales corresponden al ambiente
academico y no constituyen una certificacion
de seguridad para produccion.

## 5. Riesgos residuales y tratamiento

### RR01 - Disponibilidad del cluster

Kind utiliza un unico nodo.

Tratamiento futuro:
Implementar Kubernetes multinodo y alta disponibilidad.

### RR02 - Credenciales y tokens

Kubernetes Secrets no garantiza por si solo
cifrado en reposo. Un JWT robado puede reutilizarse
durante su periodo de vigencia.

Tratamiento futuro:
Cifrado de Secrets, gestor centralizado de secretos,
rotacion de credenciales y mecanismos antirreutilizacion.

### RR03 - Cuenta PostgreSQL compartida

Los microservicios de negocio comparten la
cuenta de aplicacion logiapp.

Tratamiento futuro:
Implementar cuentas individuales y minimo privilegio.

### RR04 - Autorizacion de datos

RBAC controla operaciones, pero no restringe
la consulta por propietario individual del pedido.

Tratamiento futuro:
Implementar autorizacion por objeto y cliente.

### RR05 - Denegacion de servicio distribuida

La prueba de carga utiliza una unica IP y el
endpoint health.

Tratamiento futuro:
Proteccion DDoS y pruebas distribuidas.

### RR06 - Auditoria

Los registros operativos no constituyen
evidencia inmutable ni no repudio criptografico.

Tratamiento futuro:
Centralizacion SIEM, retencion y almacenamiento inmutable.

### RR07 - RabbitMQ

RabbitMQ utiliza autenticacion y TLS propios.
No forma parte de la malla Istio.

Tratamiento futuro:
Revisar exposicion NodePort y segmentacion de red.

### RR08 - Keycloak

Keycloak utiliza una sola replica.

Tratamiento futuro:
Alta disponibilidad y gestion formal del ciclo
de vida de cuentas administrativas.

### RR09 - Cobertura de WAF

OWASP CRS PL1 no garantiza deteccion de todas
las variantes de ataques.

Tratamiento futuro:
Pruebas adicionales, validacion de entradas,
ajuste de reglas y revision periodica.

## 6. Aceptacion residual

Se propone aceptar temporalmente los riesgos
residuales para el laboratorio academico,
sin utilizar datos personales reales.

La aceptacion para produccion requeriria
evaluacion adicional y autorizacion formal.

## 7. Conclusion

Los siete escenarios obligatorios de seguridad
fueron superados.

La regresion de la SAGA con autenticacion JWT
finalizo correctamente en cuatro escenarios.

La prueba final de carga proceso 6001 solicitudes,
sin respuestas inesperadas ni iteraciones descartadas.

Los resultados demuestran defensa en profundidad
para los escenarios evaluados de LogiAndes.
