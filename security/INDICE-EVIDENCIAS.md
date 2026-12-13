# Indice de evidencias - Tarea 6

## Implementacion

| Componente | Evidencias |
|---|---|
| Contenedores y Kubernetes | E601-E610 |
| STRIDE inicial | E611 |
| Gateway y TLS | E612-E614 |
| WAF DetectionOnly | E615-E616 |
| WAF modo bloqueo | E617-E618 |
| Istio y mTLS | E623-E628 |
| Autorizacion entre servicios | E629-E634 |
| Keycloak persistente | E635-E639 |
| Clientes OAuth2 y roles | E640-E642 |
| Validacion criptografica JWT | E643-E646 |
| Falsos positivos WAF | E647, E649, E653 |
| Authorization Code PKCE | E650 |
| Versiones definitivas | E659 |

## Siete escenarios obligatorios

| Prueba | Resultado | Evidencia |
|---|---|---|
| SQL Injection | HTTP 403 | E619, E620, E655 |
| XSS | HTTP 403 | E619, E620, E655 |
| Rate Limiting | HTTP 429 | E621, E656, E658 |
| JWT ausente, invalido y expirado | HTTP 401 | E645, E648 |
| Auditor ejecutando escritura | HTTP 403 | E651, E652 |
| Conexion sin mTLS | Rechazada | E633, E634 |
| Identidad no autorizada | HTTP 403 | E632, E634 |

## Regresiones

| Prueba | Evidencia |
|---|---|
| SAGA con JWT | E654 |
| WAF definitivo | E655 |
| Rate limiting con iteraciones descartadas | E656 |
| Estabilidad posterior | E657 |
| Rate limiting definitivo | E658 |
| Versiones unificadas | E659 |
| SAGA con version definitiva | E660 |

## Documentacion

- security/stride/STRIDE-INICIAL.md
- security/stride/STRIDE-FINAL.md
- security/stride/ANALISIS-WAF.md
- security/stride/ANALISIS-RATE-LIMITING.md
- security/stride/ANALISIS-MTLS.md
- security/stride/ANALISIS-AUTORIZACION.md
- security/stride/WELL-ARCHITECTED-SEGURIDAD.md
- security/keycloak/ANALISIS-JDBC.md
- adr/0007-malla-de-servicios.md
- adr/0008-validacion-jwt.md
- adr/0009-nivel-paranoia-waf.md
- diagramas/arquitectura-seguridad-tarea6.mmd

## Cierre tecnico

| Validacion | Evidencia |
|---|---|
| Retiro NodePort y regresion RabbitMQ | E661 |

## Integridad documental

- 61 evidencias principales: E601 a E661.
- 3 evidencias adicionales de diagnostico.
- Total: 64 archivos de evidencia.
- Validacion de integridad: SHA256SUMS.
