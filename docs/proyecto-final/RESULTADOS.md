# Resultados experimentales - LogiAndes

## Alta disponibilidad

- PostgreSQL: tres nodos con Patroni.
- RabbitMQ: tres nodos y treinta colas Quorum.
- Kubernetes: tres nodos.
- MinIO distribuido: cuatro nodos.

## Rendimiento y escalabilidad

- HPA: escalamiento observado de dos a tres replicas.
- Prueba HTTP: 2700 solicitudes exitosas.
- Prueba de volumen: 300 pedidos confirmados.
- KEDA: activacion y reduccion automatica de consumidores.
- Scale-to-Zero en facturacion worker y notificaciones.

## Seguridad

- JWT RS256.
- Validacion de firma criptografica.
- OAuth2 y OIDC.
- PKCE S256.
- Autorizacion RBAC.
- Istio mTLS STRICT.
- Bloqueo de pruebas SQLi y XSS mediante WAF.

## Observabilidad

- 22 paneles Grafana.
- 25 consultas PromQL validadas.
- 7 capturas graficas almacenadas.

## Respaldo y recuperacion

- Dos repositorios S3.
- Respaldos cifrados mediante pgBackRest.
- Restauracion de 788006 registros.
- Integridad verificada en diez tablas.
- Coincidencia de hashes antes y despues de restaurar.

## Resiliencia

| Prueba | Resultado | Evidencia |
|---|---|---|
| Eleccion PostgreSQL | 3 s | E958 |
| Recuperacion API | 9 s observados | E962 |
| Reincorporacion PG1 | 5 s | E965 |
| Eleccion RabbitMQ | 4 s | E973 |
| Recuperacion Kubernetes | 5 s | E980 |
| Operacion degradada MinIO | 37 s | E989 |
| Integridad objetos MinIO | 3/3 | E992 |
| SAGA integral | 4/4 | E994 |
| Persistencia final | Correcta | E995 |

## Validacion funcional final

| Escenario | Resultado | Duracion |
|---|---|---:|
| NORMAL | CONFIRMADO | 1.212 s |
| SIN_CREDITO | CANCELADO | 0.662 s |
| SIN_VEHICULO | CANCELADO | 1.088 s |
| FALLO_CONFIRMACION | CANCELADO | 1.356 s |

- Duracion promedio: 1.0795 segundos.
- Facturas generadas: 1.
- Compensaciones ejecutadas: 3.
- Notificaciones generadas: 4.
- Eventos Outbox publicados: 28.
- Eventos pendientes: 0.
- Duplicados Inbox detectados: 0.

## Consideraciones

Los resultados corresponden a pruebas controladas
en un laboratorio academico.

Los tiempos observados no constituyen un RTO integral
ni un acuerdo de nivel de servicio productivo.

## Resultados consolidados del cierre final

### Observabilidad

- Prometheus, Grafana, Loki, Tempo y Alloy operativos.
- OpenTelemetry integrado en los microservicios.
- Propagacion W3C Trace Context.
- Traza normal: 19 spans y 8 servicios.
- Traza de compensacion: 26 spans y 7 servicios.
- 20 reglas de registro y 10 reglas de alerta.

### Resiliencia

- PostgreSQL: eleccion de nuevo lider en 3 segundos.
- Recuperacion HTTP observada en aproximadamente 9 segundos.
- Kubernetes: drenado parcial en 33 segundos.
- Facturacion: suspension controlada de 52 segundos.
- Recuperacion de factura tras reactivacion: 9,593 segundos.
- Factura 31930 generada correctamente.
- Sin duplicados ni perdida del mensaje probado.

### Escalabilidad

- HPA Pedidos: escalado de 2 a 3 replicas.
- KEDA: escalado dinamico de consumidores.
- Prueba de 300 pedidos con respuestas HTTP 201.
- 300 pedidos confirmados y 300 facturas.
- Sin eventos Outbox pendientes al finalizar.

### Rendimiento SQL

- 300 consultas de negocio.
- 303 mediciones incluyendo consultas auxiliares.
- P50 agregado: 0,158 ms.
- P95 agregado: 92,432 ms.
- P99 agregado: 160,511 ms.
- Maximo: 1131,053 ms.

### FinOps

Escenario minimo: 416,24 USD/mes.
Escenario medio: 421,07 USD/mes.
Escenario pico: 435,97 USD/mes.

Costos referenciales sujetos a los supuestos del modelo.

### Reproducibilidad

- Nueve manifiestos actualizados a version 8.0.0.
- Esquema SQL y migracion de trazabilidad disponibles.
- Makefile validado mediante simulacion.
- Manual de despliegue actualizado a 21 secciones.
