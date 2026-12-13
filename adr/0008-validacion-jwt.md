# ADR-008: Ubicacion de la validacion JWT

- **Estado:** Aceptado para laboratorio
- **Fecha:** 2026-12-13
- **Responsable:** Gonzalo Sarmiento

## Contexto

LogiAndes requiere autenticar clientes externos,
integraciones y usuarios con diferentes roles.

## Decision

Validar JWT en el microservicio Pedidos
mediante un modulo de seguridad reutilizable.

Keycloak actua como proveedor de identidad.

El Gateway aplica TLS, WAF y rate limiting,
mientras Pedidos realiza autenticacion JWT
y autorizacion de operaciones.

## Controles

- Algoritmo permitido: RS256.
- Validacion de firma mediante JWKS.
- Issuer esperado: realm logiandes.
- Audience requerida: logiandes-api.
- Validacion de expiracion.
- Vigencia del token: 300 segundos.
- Validacion del tipo Bearer.
- Autorizacion por roles.
- JWKS interno protegido mediante mTLS.
- HTTP 401 para autenticacion invalida.
- HTTP 403 para permisos insuficientes.

## Alternativas consideradas

1. Validacion exclusivamente en Gateway.
2. Validacion independiente en cada servicio.
3. Validacion mediante politicas JWT de Istio.

## Justificacion

Pedidos concentra las operaciones de negocio
expuestas a los clientes y permite aplicar
autorizacion cercana a cada operacion.

Facturacion utiliza identidad de servicio
mediante Istio y no recibe solicitudes
directas de clientes externos.

## Consecuencias

- Dependencia de Keycloak para claves JWKS.
- Uso de cache de claves publicas.
- Separacion entre autenticacion y transporte.
- Necesidad de proteger nuevas rutas.
- Autorizacion por objeto pendiente.

## Cumplimiento

- E643: Firma RS256 valida.
- E645: JWT ausente, invalido y manipulado.
- E646: JWKS mediante mTLS.
- E648: JWT expirado.
- E650: Authorization Code PKCE.
- E651: RBAC del auditor.
- E652: Integridad de PostgreSQL.
- E660: Regresion SAGA con JWT.
