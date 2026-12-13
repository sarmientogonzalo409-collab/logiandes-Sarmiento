# Evaluación Well-Architected - Tarea 5

Proyecto: LogiAndes
Responsable: Gonzalo Sarmiento
Fecha: 2026-12-13

## 1. Fiabilidad

### Controles implementados

- RabbitMQ con tres brokers.
- Quorum queues.
- Mensajes persistentes.
- Publisher Confirms.
- Transactional Outbox.
- Consumidores idempotentes.
- ACK manual posterior al commit.
- Reintentos y Dead Letter Queue.
- SAGA con acciones compensatorias.
- PostgreSQL con Patroni y HAProxy.

### Resultados

- 15000 pedidos finalizados.
- 135750 entregas conciliadas.
- Cero entregas faltantes.
- Cero efectos duplicados detectados.
- Recuperación de consumidor interrumpido.
- Recreación de un broker RabbitMQ.

### Recomendaciones

- Distribuir brokers en nodos Kubernetes independientes.
- Implementar separación física de dominios de fallo.
- Medir tiempos exactos de recuperación.
- Automatizar pruebas periódicas de resiliencia.

## 2. Seguridad

### Controles implementados

- AMQP sobre TLS.
- PostgreSQL con sslmode verify-full.
- Usuarios individuales por servicio.
- Permisos diferenciados sobre colas y exchanges.
- Exclusión de secretos del repositorio.

### Recomendaciones

- Automatizar rotación de certificados y credenciales.
- Integrar la gestión de secretos con Vault.
- Evaluar aislamiento adicional de routing keys.
- Completar pruebas específicas de publicación denegada.
- Evaluar cifrado del almacenamiento de RabbitMQ.

## 3. Eficiencia del rendimiento

### Resultados experimentales

| Indicador | Resultado |
|---|---:|
| Tasa objetivo de generación | 50 pedidos/s |
| Tasa efectiva HTTP | 49.99 pedidos/s |
| Latencia media HTTP | 81.22 ms |
| Latencia p95 HTTP | 230.22 ms |
| Procesamiento inicial SAGA | 1.36 pedidos/s |
| Procesamiento inicial escalado | 4.13 pedidos/s |
| Factor de mejora observado | 3.04 |

El sistema mantuvo la aceptación de solicitudes
durante el experimento, pero presentó acumulación
de mensajes durante el procesamiento asíncrono.

Se realizó escalamiento horizontal, alcanzando
13 instancias de consumidores.

### Recomendaciones

- Implementar reutilización de conexiones PostgreSQL.
- Evaluar connection pooling.
- Reutilizar validadores JSON Schema.
- Optimizar publicación de mensajes Outbox.
- Evaluar escalamiento automático por profundidad
  de cola.
- Medir latencia extremo a extremo de la SAGA.
- Establecer pruebas de capacidad sostenida.

## 4. Optimización de costos

### Situación actual

El laboratorio utiliza WSL, Docker y Kubernetes Kind.

Los componentes comparten un equipo anfitrión
con ocho procesadores lógicos y 7.6 GiB de RAM.

No se midieron costos reales de infraestructura
cloud durante esta tarea.

### Recomendaciones

- Dimensionar recursos según demanda.
- Evaluar consumo de CPU, memoria y almacenamiento.
- Ajustar réplicas según acumulación de mensajes.
- Evaluar costos antes de migrar a producción.
- Definir retención para Outbox, Inbox y DLQ.

## 5. Excelencia operativa

### Controles implementados

- Infraestructura y topología versionadas.
- Scripts reproducibles.
- Catálogo de contratos JSON.
- ADR de coordinación SAGA.
- Evidencias de pruebas.
- Registros de ejecución.
- Conciliación automatizada de entregas.

### Recomendaciones

- Implementar dashboards con Prometheus y Grafana.
- Configurar alertas de profundidad de colas.
- Configurar alertas de DLQ.
- Monitorear antigüedad de mensajes pendientes.
- Automatizar despliegues y pruebas.
- Formalizar procedimientos de recuperación.

## 6. Conclusión

La arquitectura demuestra consistencia eventual,
recuperación ante interrupciones controladas e
idempotencia en los escenarios evaluados.

La principal oportunidad de mejora corresponde
a la capacidad de procesamiento asíncrono bajo
cargas sostenidas.

Los resultados corresponden a un laboratorio
con dominios de fallo físicos compartidos y no
constituyen una certificación de disponibilidad
ni capacidad productiva.


## 7. Validaciones complementarias

### Monitoreo de mensajes no procesables

Se implemento un script de monitoreo mediante
RabbitMQ CLI para las seis Dead Letter Queues.

Resultados:

- DLQ monitoreadas: 6.
- Mensajes defectuosos intencionales: 1.
- Alertas detectadas: 1.
- Cola afectada: rastreo.dlq.

Evidencia: E533-monitoreo-dlq.txt.

El exportador Prometheus se encuentra habilitado.
La integracion con una plataforma externa de
monitoreo constituye una mejora futura.

### Integridad documental

Se calcularon hashes SHA-256 de las 34 evidencias
experimentales de la Tarea 5.

La comprobacion inicial de integridad fue exitosa
para los 34 archivos.

Inventario:

evidencias/tarea5/SHA256SUMS.txt

