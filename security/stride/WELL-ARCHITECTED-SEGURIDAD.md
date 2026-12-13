# Evaluacion Well-Architected
## Pilar de seguridad - LogiAndes Tarea 6

- Responsable: Gonzalo Sarmiento
- Fecha: 2026-12-13
- Ambiente: Laboratorio Kubernetes Kind

## 1. Objetivo

Evaluar la arquitectura implementada frente
a los principios del pilar de seguridad del
AWS Well-Architected Framework.

La evaluacion es cualitativa y academica.
No constituye una certificacion de AWS
ni una evaluacion formal de produccion.

## 2. Evaluacion de principios

| Principio | Control implementado | Evidencia | Evaluacion |
|---|---|---|---|
| Identidad solida | Keycloak, PKCE, JWT, RBAC y ServiceAccounts | E605, E642, E650, E651 | Parcialmente satisfecho |
| Trazabilidad | Registros WAF, Envoy y autenticacion | E620, E634, E645 | Parcialmente satisfecho |
| Seguridad en todas las capas | WAF, TLS, mTLS y AuthorizationPolicy | E626, E633, E655 | Parcialmente satisfecho |
| Automatizacion de seguridad | Manifiestos Kubernetes y scripts de pruebas | E659, E660 | Parcialmente satisfecho |
| Proteccion de datos | TLS PostgreSQL, AMQPS y mTLS | E606, E646 | Parcialmente satisfecho |
| Reducir acceso humano a datos | Identidades de servicio y autorizacion RBAC | E631, E632, E651 | Parcialmente satisfecho |
| Preparacion ante incidentes | Registros, STRIDE y pruebas controladas | E647, E648, E655 | Parcialmente satisfecho |

## 3. Fortalezas

- Defensa en profundidad.
- Identidades independientes de microservicios.
- Autenticacion OAuth2 y OIDC.
- Validacion criptografica de tokens.
- Autorizacion de usuarios y servicios.
- Cifrado de comunicaciones.
- Proteccion contra inyecciones evaluadas.
- Limitacion de solicitudes por IP.
- Configuracion versionada.
- Pruebas reproducibles de seguridad.

## 4. Brechas identificadas

- Falta de Kubernetes multinodo.
- Keycloak con una sola replica.
- Cifrado de Secrets en reposo no verificado.
- Cuenta PostgreSQL compartida.
- Ausencia de autorizacion por propietario.
- Ausencia de SIEM centralizado.
- Ausencia de pruebas DDoS distribuidas.
- Ausencia de un plan formal de respuesta
  a incidentes validado experimentalmente.
- Necesidad de revision de vulnerabilidades
  y dependencias de las imagenes.

## 5. Plan de mejora

| ID | Accion | Prioridad |
|---|---|---|
| WA01 | Centralizar y proteger secretos | Alta |
| WA02 | Implementar autorizacion por objeto | Alta |
| WA03 | Aplicar minimo privilegio en PostgreSQL | Alta |
| WA04 | Centralizar registros en SIEM | Alta |
| WA05 | Implementar alta disponibilidad | Alta |
| WA06 | Automatizar escaneo de imagenes | Media |
| WA07 | Ejecutar simulacros de incidentes | Alta |
| WA08 | Ejecutar pruebas distribuidas de carga | Media |
| WA09 | Automatizar rotacion de credenciales | Alta |

## 6. Conclusion

La arquitectura implementa controles de
defensa en profundidad alineados con los
principios del pilar de seguridad.

Los siete escenarios obligatorios fueron
superados y la SAGA mantiene su funcionamiento
con autenticacion JWT habilitada.

Los riesgos residuales se documentan en
STRIDE-FINAL.md.

La solucion es adecuada para los objetivos
academicos evaluados, pero requiere mejoras
antes de su despliegue en produccion.
