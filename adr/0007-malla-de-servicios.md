# ADR-007: Malla de servicios

- **Estado:** Aceptado para laboratorio
- **Fecha:** 2026-12-13
- **Responsable:** Gonzalo Sarmiento

## Contexto

LogiAndes utiliza microservicios desplegados
en Kubernetes que requieren autenticacion
mutua, cifrado de comunicaciones internas
y autorizacion basada en identidad.

## Decision

Implementar Istio 1.32.0 con proxies Envoy,
ServiceAccounts independientes y mTLS STRICT
en el namespace logiandes.

Aplicar AuthorizationPolicy para permitir
exclusivamente las comunicaciones autorizadas
en los servicios protegidos:

- Gateway hacia Pedidos.
- Gateway hacia endpoints OIDC de Keycloak.
- Pedidos hacia Facturacion.
- Pedidos hacia JWKS de Keycloak.

El puerto HTTPS externo del Gateway utiliza
TLS administrado por Nginx.

RabbitMQ conserva AMQPS y PostgreSQL conserva
TLS fuera de la malla.

## Alternativas consideradas

1. Sin malla: TLS y autorizacion implementados
   individualmente en cada servicio.

2. Linkerd: malla ligera con autenticacion
   mutua y politicas de autorizacion.

3. Istio: malla con identidad SPIFFE,
   AuthorizationPolicy y telemetria integrada.

## Justificacion

Istio permite centralizar las politicas de
seguridad del trafico entre servicios y
verificar las identidades mediante metricas
y registros de Envoy.

## Consecuencias

- Incremento del consumo de recursos.
- Mayor complejidad operativa.
- Gestion automatizada de identidades y certificados.
- Separacion entre seguridad de transporte
  y logica de negocio.
- Necesidad de administrar politicas y
  excepciones de comunicacion.

## Cumplimiento

- E626: Comunicacion mTLS validada.
- E629: Autorizacion Gateway hacia Pedidos.
- E631: Pedidos hacia Facturacion autorizado.
- E632: Notificaciones hacia Facturacion rechazado.
- E633: Conexion sin mTLS rechazada.
- E634: Registros y metricas de autorizacion.
- E646: JWKS protegido mediante mTLS.
- E660: Regresion SAGA exitosa.

## Riesgo residual

El cluster Kind posee un unico nodo.
No se garantiza alta disponibilidad del plano
de control ni aislamiento completo de red.
