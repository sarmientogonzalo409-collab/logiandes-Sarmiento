# ADR-0013: Observabilidad distribuida y SLO

## Estado

Aceptado y validado parcialmente en laboratorio.

Fecha: 2026-12-20.
Responsable: Gonzalo Sarmiento.

## Contexto

La arquitectura distribuida requiere correlacionar
metricas, logs y trazas de solicitudes asincronas.

## Alternativas

1. Logs independientes por contenedor.
2. Plataforma comercial de observabilidad.
3. Herramientas abiertas e instrumentacion estandar.

## Decision

Adoptar la tercera alternativa mediante:

- Prometheus para metricas.
- Grafana para visualizacion.
- Loki para logs.
- Alloy para recoleccion de logs.
- Tempo para trazas.
- OpenTelemetry para instrumentacion.
- W3C Trace Context para propagacion.
- Reglas de SLO y alertas burn rate.

Persistir el contexto de trazabilidad en Outbox
y propagarlo mediante los mensajes RabbitMQ.

## Objetivos

- Disponibilidad objetivo: 99,9 % en 30 dias.
- Latencia API p95 inferior a 400 ms.
- Latencia API p99 inferior a 1000 ms.
- Monitoreo de errores y presupuesto de error.
- Monitoreo de colas, DLQ y replicas.

## Resultados

- Traza normal: 19 spans y 8 servicios.
- Traza de compensacion: 26 spans y 7 servicios.
- Correlacion de logs mediante trace_id.
- 20 reglas de registro.
- 10 reglas de alerta.
- Dashboards de rendimiento y SLO.
- Runbook de respuesta a alertas.

## Consecuencias positivas

- Diagnostico de operaciones distribuidas.
- Seguimiento de compensaciones SAGA.
- Identificacion de retrasos asincronos.
- Evaluacion de indicadores operativos.
- Configuraciones versionadas como codigo.

## Consecuencias negativas

- Mayor consumo de memoria y almacenamiento.
- Necesidad de gestionar retencion.
- Complejidad de instrumentacion.
- Riesgo de registrar informacion sensible.

## Limitaciones

- No existe historial completo de 30 dias.
- El SLI HTTP aproxima el SLO funcional.
- Las alertas no fueron probadas en estado firing.
- No existe envio externo mediante Alertmanager.
- La cobertura de metricas WAF es incompleta.
- La cobertura de trazas no incluye todos los
  componentes internos de infraestructura.
- OTLP HTTP interno sin TLS dedicado en laboratorio.

## Evidencias

- E1032-E1054: Loki, Tempo y Alloy.
- E1058-E1079: instrumentacion OpenTelemetry.
- E1089-E1104: trazabilidad y correlacion.
- E1109-E1113: reglas y dashboard SLO.
- E1126: visualizacion de resiliencia.
