# Limitaciones y oportunidades de mejora

## 1. Infraestructura

El laboratorio integrado se ejecuta sobre un unico
equipo anfitrion mediante WSL, Docker y Kubernetes Kind.

La redundancia implementada permite validar fallos
controlados de componentes individuales, pero no
garantiza continuidad ante la perdida del anfitrion.

## 2. PostgreSQL

Se valido la eleccion automatica de un nuevo lider,
la reincorporacion del nodo afectado y la integridad
de los registros.

Los tiempos experimentales no representan un RTO
garantizado para ambientes productivos.

## 3. RabbitMQ

Se valido la continuidad del procesamiento mediante
colas Quorum y la detencion controlada de una
instancia de RabbitMQ.

No se simulo la perdida fisica de un nodo Kubernetes.

## 4. Kubernetes

Se comprobo la recuperacion automatica de replicas.

Como mejora se recomienda implementar
PodDisruptionBudget y validar fallos completos
de nodos independientes.

## 5. Almacenamiento

Se valido la lectura y escritura de objetos cifrados
con un nodo MinIO fuera de servicio.

No se certifico un proceso completo de healing.

KES, Vault y los balanceadores requieren una
evaluacion adicional de alta disponibilidad.

## 6. Escalabilidad

Se valido HPA de dos a tres replicas.

KEDA demostro Scale-to-Zero y activacion automatica
de consumidores.

Facturacion y Notificaciones alcanzaron una replica
durante las pruebas. Rastreo alcanzo dos replicas.

Durante la prueba de 300 pedidos se observo una
acumulacion temporal en el Orquestador SAGA.

## 7. Observabilidad

Se implementaron 22 paneles Grafana y se validaron
25 consultas PromQL.

Algunos endpoints internos del plano de control
Kubernetes no estuvieron disponibles para Prometheus.

Se recomienda incorporar almacenamiento persistente
para Grafana y ampliar la retencion de metricas.

## 8. Seguridad

Se validaron autenticacion JWT, autorizacion RBAC,
mTLS, PKCE y proteccion WAF.

La auditoria Gitleaks requiere cerrar la revision
de los hallazgos antes de publicar el repositorio.

## 9. Continuidad operativa

Se comprobaron respaldos cifrados y restauracion
desde un repositorio S3 alternativo.

La automatizacion mediante cron depende de que
el entorno WSL permanezca disponible.

## 10. Evolucion hacia produccion

- Distribuir componentes entre hosts independientes.
- Implementar alta disponibilidad de balanceadores.
- Fortalecer la gestion centralizada de secretos.
- Incorporar alertamiento y monitoreo externo.
- Validar recuperacion ante perdida de un sitio.
- Automatizar despliegues mediante CI/CD.
- Ejecutar pruebas prolongadas de rendimiento.
- Evaluar costos y dimensionamiento en Azure.

## Limitaciones del cierre final

- El laboratorio se ejecuta localmente sobre WSL y KIND.
- No representa un despliegue multizona real en Azure.
- No se ha repetido la instalacion completa desde cero.
- El tiempo total de redespliegue no fue medido.
- El drenado de Kubernetes fue parcial.
- No se demostro RPO bajo carga transaccional continua
  para todos los escenarios de fallo.
- El experimento de facturacion comprobo la recuperacion
  de un mensaje, no una carga moderada sostenida.
- Los percentiles SQL incluyen consultas auxiliares
  y no representan una prueba concurrente.
- La consulta Outbox presenta oportunidades de optimizacion.
- La retencion de Prometheus no cubre 30 dias completos.
- El SLI HTTP es una aproximacion tecnica del SLO funcional.
- Las alertas fueron configuradas, pero no se demostro
  su activacion ni el envio externo de notificaciones.
- La cobertura de metricas WAF es incompleta.
- Los costos FinOps utilizan tarifas y demandas supuestas.
- El modelo no representa una factura real de Azure.
- El escalado maximo simultaneo de todos los consumidores
  no fue demostrado.
