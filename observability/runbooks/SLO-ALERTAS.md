# Runbook de observabilidad LogiAndes

## Objetivos

- Disponibilidad: 99.9% en 30 dias.
- Latencia API p95: inferior a 400 ms.
- Latencia API p99: inferior a 1000 ms.
- Error Budget: 0.1%.

## Alertas y acciones

| Alerta | Accion operativa |
|---|---|
| BurnRateCritical | Revisar errores HTTP, Gateway y dependencias |
| BurnRateHigh | Identificar servicio degradado y contener incidente |
| BurnRateModerate | Analizar tendencia y planificar correccion |
| BurnRateSustained | Revisar consumo del presupuesto de errores |
| APIHighLatency | Revisar CPU, HPA, PostgreSQL y trazas Tempo |
| APIUnavailable | Revisar pods, nodos, eventos e Istio |
| ReplicasUnavailable | Revisar scheduling y recursos |
| RabbitMQBacklog | Revisar consumidores y escalado KEDA |
| RabbitMQNoConsumers | Revisar deployments y conectividad AMQP |
| DLQIncrease | Analizar mensaje fallido sin eliminar evidencia |

## Diagnostico

1. Identificar alerta en Prometheus.
2. Revisar dashboard Grafana.
3. Consultar registros centralizados en Loki.
4. Correlacionar Trace ID con Tempo.
5. Identificar causa y ejecutar recuperacion.
6. Verificar normalizacion de indicadores.
7. Registrar incidente y evidencias.

## Limitaciones del laboratorio

- Disponibilidad HTTP como indicador tecnico parcial.
- El SLO funcional de SAGA requiere medicion complementaria.
- Historial inferior a la ventana objetivo de 30 dias.
- Alertas evaluadas directamente por Prometheus.
- Sin notificacion externa mediante Alertmanager.
- Escalado a cero de consumidores mediante KEDA.
- Mensaje de prueba conservado en rastreo.dlq.
