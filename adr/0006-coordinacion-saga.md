# ADR-0006: Coordinación de transacciones distribuidas mediante SAGA

- **Estado:** Aceptado y validado experimentalmente en laboratorio.
- **Fecha:** 2026-12-13
- **Responsable:** Gonzalo Sarmiento

## Contexto

LogiAndes requiere coordinar el procesamiento
de pedidos entre diferentes servicios,
manteniendo la consistencia de las operaciones
ante fallos parciales.

La arquitectura incorpora PostgreSQL con Patroni,
RabbitMQ y servicios independientes para pedidos,
crédito, despacho, rastreo, facturación y
notificaciones.

La ejecución de una operación empresarial requiere
reservar crédito, asignar un vehículo y confirmar
el pedido.

Cuando una operación no puede completarse,
se deben ejecutar acciones compensatorias.

## Alternativas consideradas

### Transacciones distribuidas mediante Two-Phase Commit

Ventajas:

- Coordinación transaccional centralizada.
- Garantías de atomicidad entre participantes compatibles.

Desventajas:

- Mayor acoplamiento entre componentes.
- Posibilidad de bloqueo de recursos.
- Dependencia de participantes compatibles.
- Menor autonomía de los servicios.

### SAGA mediante coreografía

Ventajas:

- Menor dependencia de un coordinador central.
- Comunicación mediante eventos.
- Autonomía de los participantes.
- Escalabilidad independiente.

Desventajas:

- Mayor dificultad de seguimiento del proceso.
- Complejidad para identificar dependencias.
- Compensaciones distribuidas.
- Mayor dificultad de diagnóstico y trazabilidad.

### SAGA mediante orquestación

Ventajas:

- Coordinación explícita del proceso empresarial.
- Estados y transiciones identificables.
- Gestión centralizada de compensaciones.
- Mayor facilidad de auditoría.
- Seguimiento de operaciones pendientes.
- Posibilidad de escalar el coordinador.

Desventajas:

- Mayor dependencia lógica del orquestador.
- Posible cuello de botella.
- Complejidad en la gestión de estados.
- Necesidad de persistencia y recuperación.

## Decisión

Adoptar el patrón SAGA mediante orquestación
para coordinar el ciclo de vida de los pedidos.

Utilizar RabbitMQ como intermediario de mensajes
y PostgreSQL como almacenamiento persistente
de estados y operaciones.

Implementar Transactional Outbox para garantizar
la atomicidad entre las operaciones locales
y la generación de mensajes.

Implementar consumidores idempotentes mediante
el patrón Inbox y confirmaciones manuales.

## Clasificación arquitectónica

Según las dimensiones de coordinación de
workflows descritas por Ford y colaboradores,
la solución presenta:

- Comunicación predominantemente asíncrona.
- Coordinación mediante orquestación.
- Consistencia eventual entre operaciones.
- Recuperación mediante compensaciones.

Las transacciones locales mantienen atomicidad
en PostgreSQL.

No se implementa una transacción ACID distribuida
entre todos los servicios.

## Flujo principal

1. Registrar el pedido en estado PENDIENTE.
2. Generar el evento pedido.creado.v1.
3. Solicitar la reserva de crédito.
4. Solicitar la asignación de vehículo.
5. Confirmar el pedido.
6. Actualizar rastreo.
7. Generar el registro de facturación.
8. Generar el registro de notificación.

## Acciones compensatorias

### Crédito insuficiente

Cancelar el pedido sin reservar crédito
ni asignar vehículo.

### Vehículo no disponible

Liberar el crédito previamente reservado
y cancelar el pedido.

### Fallo de confirmación

Liberar el vehículo asignado.

Liberar el crédito reservado.

Cancelar el pedido.

Las compensaciones se registran en PostgreSQL
para mantener trazabilidad.

## Garantías de mensajería

- Mensajes persistentes.
- Quorum queues con tres réplicas.
- Publisher Confirms.
- ACK manual posterior al commit.
- Identificación mediante message_id.
- Idempotencia por consumidor.
- Transactional Outbox.
- Reintentos de 5, 30 y 120 segundos.
- Dead Letter Queue por dominio.
- Entrega al menos una vez.

La arquitectura no garantiza entrega exactamente
una vez por parte del broker.

La idempotencia evita repetir los efectos
transaccionales asociados a un mismo mensaje.

## Seguridad

- Comunicación AMQP mediante TLS.
- Validación del certificado del servidor.
- Usuarios independientes por servicio.
- Restricciones de acceso a colas y exchanges.
- Principio de mínimo privilegio.
- Exclusión de credenciales del repositorio Git.
- Conexiones PostgreSQL con sslmode verify-full.

## Resultados experimentales

| Indicador | Resultado |
|---|---:|
| Escenarios funcionales validados | 4 |
| Compensaciones en pruebas funcionales | 3 |
| Publicaciones duplicadas intencionales | 5 |
| Entregas duplicadas ignoradas | 15 |
| Efectos duplicados observados | 0 |
| Pruebas de autorización reportadas correctas | 15/15 |
| Pedidos persistidos después de rollback | 0 |
| Eventos persistidos después de rollback | 0 |
| Reintentos configurados | 5, 30 y 120 s |
| Mensajes intencionales en DLQ | 1 |
| Pedidos procesados en prueba piloto | 100 |
| Solicitudes aceptadas en carga definitiva | 15000 |
| Tasa efectiva de aceptación HTTP | 49.99 pedidos/s |
| Latencia media HTTP | 81.22 ms |
| Latencia p95 HTTP | 230.22 ms |
| Interrupción programada de facturación | 65 s |
| Brokers recreados durante la carga | 1 |

La prueba definitiva mantuvo la generación de
pedidos durante aproximadamente cinco minutos.

La conciliación final de todos los pedidos
y mensajes fue completada sin diferencias.

## Escalamiento horizontal

Durante el procesamiento se identificó una
acumulación de mensajes en el orquestador.

Se incrementaron las instancias de consumidores
sin eliminar mensajes existentes.

Distribución final:

| Consumidor | Instancias |
|---|---:|
| Orquestador | 4 |
| Despacho | 3 |
| Crédito | 2 |
| Rastreo | 2 |
| Facturación | 1 |
| Notificaciones | 1 |

La velocidad observada pasó inicialmente de
1.36 a 4.13 pedidos finalizados por segundo.

El factor de mejora observado fue de 3.04.

Las mediciones se realizaron durante diferentes
etapas del vaciado de las colas y no constituyen
una comparación estadística controlada.

## Consecuencias positivas

- Separación de responsabilidades.
- Persistencia de estados de la SAGA.
- Recuperación mediante compensaciones.
- Trazabilidad de eventos y comandos.
- Desacoplamiento temporal de los servicios.
- Capacidad de escalamiento horizontal.
- Protección frente a efectos duplicados.
- Recuperación de consumidores interrumpidos.

## Riesgos y limitaciones

- Consistencia eventual de los pedidos.
- Acumulación de mensajes durante cargas elevadas.
- Dependencia lógica del orquestador.
- Conexiones PostgreSQL nuevas por mensaje.
- Confirmación individual de publicaciones.
- Los servicios comparten una base de datos.
- Los brokers comparten un nodo Kubernetes.
- No existe tolerancia demostrada a la pérdida
  completa del equipo anfitrión.
- Los procesos de crédito, vehículos, facturación
  y notificaciones son simulaciones de laboratorio.
- No se midió nuevamente el RTO y RPO global.
- No se determinó el tiempo exacto de recuperación
  del broker debido a una condición Ready observada
  mientras el pod anterior estaba terminando.
- La prueba de publicación no autorizada requiere
  una comprobación específica con confirmaciones.
- Los permisos de escritura en exchanges directos
  compartidos no aíslan individualmente cada
  routing key por consumidor.

## Cumplimiento y controles

- Monitorear mensajes pendientes por cola.
- Monitorear mensajes sin ACK.
- Monitorear el crecimiento de la DLQ.
- Verificar la disponibilidad de los brokers.
- Conciliar pedidos, Outbox e Inbox.
- Verificar la ejecución de compensaciones.
- Revisar periódicamente los permisos.
- Evaluar reutilización de conexiones PostgreSQL.
- Evaluar escalamiento automático de consumidores.
- Mantener contratos JSON versionados.
- Ejecutar pruebas periódicas de resiliencia.

## Relación con decisiones anteriores

Este ADR complementa:

- ADR-001: Estilo arquitectónico.
- ADR-002: Recuperación ante desastres.
- ADR-003: Modelo de despliegue.
- ADR-0004: Modo de replicación.
- ADR-0005: Residencia de datos y almacenamiento.

No reemplaza las decisiones anteriores relacionadas
con replicación, almacenamiento y recuperación.

## Referencias

- Ford et al. Software Architecture: The Hard Parts.
  O'Reilly Media, 2021.
- https://www.rabbitmq.com/docs/confirms
- https://www.rabbitmq.com/docs/quorum-queues
- https://www.rabbitmq.com/docs/dlx
- https://microservices.io/patterns/data/saga.html
- https://microservices.io/patterns/data/transactional-outbox.html
- https://microservices.io/patterns/communication-style/idempotent-consumer.html

## Evidencias

- E512: SAGA exitosa.
- E513: Acciones compensatorias.
- E514: Idempotencia.
- E515: Autorización.
- E516: Rollback transaccional.
- E517: Reintentos y DLQ.
- E519: Prueba piloto de carga.
- E520: Conciliación piloto.
- E521: Carga definitiva.
- E522: Resiliencia.
- E523: Estado del procesamiento.
- E524: Rendimiento inicial.
- E525: Escalamiento horizontal.
- E526: Rendimiento posterior al escalamiento.
- E527: Escalamiento de despacho.

Las evidencias se encuentran en:

evidencias/tarea5/

## Conciliación definitiva de la prueba de carga

Fecha: 2026-12-13 09:30:17 (UTC-5).

| Indicador | Resultado |
|---|---:|
| Pedidos registrados | 15000 |
| Pedidos confirmados | 12750 |
| Pedidos cancelados | 2250 |
| Pedidos pendientes | 0 |
| Estados SAGA | 15000 |
| Créditos registrados | 14250 |
| Vehículos registrados | 13500 |
| Registros de rastreo | 30000 |
| Facturas | 12750 |
| Notificaciones | 15000 |
| Compensaciones | 2250 |
| Eventos y comandos Outbox | 93000 |
| Entregas Inbox | 135750 |
| Entregas faltantes | 0 |
| Entregas inesperadas | 0 |
| Efectos duplicados detectados | 0 |
| Créditos pendientes de liberar | 0 |
| Vehículos pendientes de liberar | 0 |
| Inconsistencias SAGA | 0 |
| Outbox pendientes | 0 |
| Errores de conciliación | 0 |

La conciliación individual mediante message_id
y consumidor confirma la correspondencia entre
las entregas esperadas y las procesadas.

El experimento demuestra consistencia eventual
y ausencia de pérdidas de entregas detectadas
en el conjunto evaluado.

La tasa de aceptación HTTP no equivale a la tasa
de finalización de la SAGA.

Fue necesario escalar horizontalmente los
consumidores para acelerar el vaciado de las colas.

La primera conciliación presentó una interrupción
SSL durante una consulta correlacionada y se
realizó mientras existían notificaciones pendientes.

Se optimizó la consulta mediante agrupación
y se ejecutó nuevamente sin diferencias.

## Evidencias definitivas

- E529: Conciliación definitiva.
- E530: Estado final de las colas RabbitMQ.
- E531: Validación definitiva de contratos JSON.

