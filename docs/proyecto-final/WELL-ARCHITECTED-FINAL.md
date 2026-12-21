# Evaluacion Well-Architected final

Proyecto: LogiAndes
Responsable: Gonzalo Sarmiento
Fecha: 2026-12-20

## Metodologia

Evaluacion academica de cinco pilares.
R-01 a R-07 conservan la linea base de Tarea 1.
WA01 a WA09 corresponden al plan de Tarea 6.
F-01 a F-09 son riesgos complementarios del cierre.

Mitigado: control demostrado en el escenario evaluado.
Aceptado: riesgo tolerado justificadamente en laboratorio.
Pendiente: requiere controles o validaciones adicionales.

## Matriz de riesgos

| ID | Pilar | Riesgo | Criticidad inicial | Control implementado | Evidencia | Riesgo residual | Estado | Accion futura |
|---|---|---|---|---|---|---|---|---|
| R-01 | Fiabilidad | Servidor unico y respaldos locales | Alta | Patroni, RabbitMQ Quorum, MinIO distribuido y pgBackRest | E949-E950; E958-E973; E989; E1118 | Anfitrion compartido y ausencia de DR regional probado | Pendiente | Validar Multi-AZ, copias externas inmutables y DR integral |
| R-02 | Fiabilidad | Dependencia sincrona del SRI | Alta | SAGA, RabbitMQ, Outbox, Inbox, Retry y DLQ | E885-E905; E1124-E1126 | Integracion tributaria real no validada | Pendiente | Validar integracion SRI y conciliacion tributaria |
| R-03 | Seguridad | Proteccion de datos y transferencias internacionales | Alta | TLS, SSE-KMS, Vault, IAM y ADR de residencia | E919-E925; ADR-0006 | Evaluacion legal y contractual pendiente | Pendiente | Aprobar residencia, transferencias y tratamiento de datos |
| R-04 | Rendimiento | Picos 3x y latencia desde Ecuador | Alta | HPA, KEDA y pruebas de carga | E867-E874; ADR-0011 | Sin mediciones por ciudad ni capacidad productiva certificada | Pendiente | Validar carga sostenida y latencia desde las tres ciudades |
| R-05 | Excelencia operativa | Ausencia de monitoreo y trazabilidad | Media | Prometheus, Grafana, Loki, Tempo, Alloy y OpenTelemetry | E1092-E1113 | Retencion insuficiente y alertamiento externo pendiente | Pendiente | Ampliar retencion y validar alertas y SLI funcional |
| R-06 | Costos | Ausencia de presupuesto y modelo de costos | Media | FinOps con tres escenarios y Scale-to-Zero | E1129-E1130 | Tarifas hipoteticas y costos productivos sin verificar | Pendiente | Estimar costos reales Azure, presupuestos y retencion |
| R-07 | Operacion y seguridad | Gobierno de credenciales y despliegues | Media | IaC, manifiestos, Makefile y exclusiones Git | E998-E1014; E1133-E1137 | Auditoria Git y despliegue desde cero pendientes | Pendiente | Cerrar Gitleaks, rotacion y automatizacion CI/CD |
| WA01 | Seguridad | Centralizar y proteger secretos | Alta | Vault, KES, Kubernetes Secrets y exclusiones Git | E923; E998-E1014 | Cifrado de Secrets en reposo no verificado | Pendiente | Integrar gestion centralizada de secretos |
| WA02 | Seguridad | Ausencia de autorizacion por objeto | Alta | JWT y RBAC | E845-E848 | Acceso por propietario no demostrado | Pendiente | Implementar y probar autorizacion por objeto |
| WA03 | Seguridad | Cuenta PostgreSQL compartida | Alta | TLS y restricciones de acceso | E834; E835 | Identidad PostgreSQL compartida | Pendiente | Crear roles independientes por microservicio |
| WA04 | Seguridad | Ausencia de SIEM centralizado | Alta | Loki y Alloy | E1045-E1054 | Correlacion de incidentes de seguridad incompleta | Pendiente | Integrar SIEM y deteccion de eventos |
| WA05 | Fiabilidad | Alta disponibilidad insuficiente | Alta | KIND multinodo, Patroni y RabbitMQ Quorum | E958; E973; E1118 | Keycloak, balanceadores y anfitrion compartido | Pendiente | Eliminar puntos unicos de fallo |
| WA06 | Seguridad | Vulnerabilidades de imagenes | Media | Versiones documentadas | E1133 | Escaneo de vulnerabilidades no demostrado | Pendiente | Incorporar escaneo de imagenes y dependencias |
| WA07 | Seguridad | Preparacion ante incidentes | Alta | Runbooks y pruebas controladas de resiliencia | E1118; E1124-E1126 | Simulacro formal de ciberincidente no realizado | Pendiente | Ejecutar simulacro de respuesta a incidentes |
| WA08 | Rendimiento | Ausencia de pruebas distribuidas de carga | Media | Pruebas locales de carga y escalabilidad | E867-E874 | Generadores de carga geograficos no evaluados | Pendiente | Ejecutar pruebas distribuidas |
| WA09 | Seguridad | Rotacion manual de credenciales | Alta | Vault, KES y certificados TLS | E919-E925 | Rotacion automatica integral no demostrada | Pendiente | Automatizar renovacion y rotacion |
| F-01 | Fiabilidad | Fallo del primario PostgreSQL | Alta | Patroni y replicacion por quorum | E958-E965 | No cubre perdida completa del sitio | Mitigado | Repetir con carga transaccional continua |
| F-02 | Fiabilidad | Interrupcion individual de RabbitMQ | Alta | Tres brokers y colas Quorum | E973-E977 | No cubre fallos simultaneos | Mitigado | Validar perdida fisica de un nodo |
| F-03 | Fiabilidad | Duplicidad de facturas | Alta | Inbox, idempotencia y restricciones UNIQUE | E885-E893; E1125 | Cobertura limitada a escenarios evaluados | Mitigado | Mantener pruebas periodicas de idempotencia |
| F-04 | Fiabilidad | Interrupcion del consumidor de facturacion | Alta | RabbitMQ durable y recuperacion KEDA | E1124-E1126 | Un mensaje validado en experimento final | Mitigado | Repetir bajo carga moderada sostenida |
| F-05 | Seguridad | Solicitudes sin autenticacion | Alta | JWT RS256, JWKS, RBAC y Keycloak | E838-E848 | Autorizacion por objeto pendiente | Mitigado | Ampliar cobertura de pruebas |
| F-06 | Seguridad | Inyecciones SQLi y XSS evaluadas | Alta | ModSecurity y OWASP CRS PL1 | E850-E852 | No garantiza proteccion universal | Mitigado | Revisar reglas y falsos positivos |
| F-07 | Rendimiento | Latencia SQL y acumulacion Outbox | Media | Mediciones SQL y monitoreo de colas | E1127-E1128; E872 | Consultas Outbox y orquestador requieren optimizacion | Pendiente | Evaluar indices, pooling y capacidad asincrona |
| F-08 | Excelencia operativa | Desellado manual de Vault | Media | Procedimiento documentado de recuperacion | E908-E913 | Intervencion manual tras reinicio | Aceptado | Aceptado solo en laboratorio; evaluar HA y auto-unseal |
| F-09 | Excelencia operativa | Redespliegue completo no validado | Alta | Makefile, IaC, manifiestos y manual | E1133-E1137 | Tiempo de reconstruccion total desconocido | Pendiente | Medir despliegue desde un entorno limpio |

## Resumen

- Total de registros: 25
- Mitigados: 6
- Aceptados: 1
- Pendientes: 18

Los riesgos relacionados pueden compartir controles.
No constituyen riesgos independientes en todos los casos.

La aceptacion de riesgos se limita al laboratorio.
No constituye una aprobacion para produccion.

La evaluacion conserva las limitaciones experimentales
y no constituye una certificacion Well-Architected.
