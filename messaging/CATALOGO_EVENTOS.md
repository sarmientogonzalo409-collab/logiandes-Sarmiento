# Catálogo de eventos y comandos LogiAndes

- Versión: 1.0
- Fecha: 2026-12-13
- Responsable: Gonzalo Sarmiento

## Objetivo

Documentar los contratos de mensajería utilizados
por los microservicios de LogiAndes, garantizando
trazabilidad, interoperabilidad y versionado.

## Estructura común

Todos los mensajes contienen:

| Campo | Tipo | Descripción |
|---|---|---|
| message_id | UUID | Identificador único del mensaje |
| pedido_id | UUID | Identificador del pedido |
| type | String | Tipo de evento o comando |
| version | Integer | Versión del contrato |
| source | String | Servicio productor |
| timestamp | Date-time | Fecha de generación |
| data | Object | Información específica |

## Exchanges

| Exchange | Tipo | Finalidad |
|---|---|---|
| logiandes.events | Topic | Eventos de negocio |
| logiandes.commands | Direct | Comandos de la SAGA |
| logiandes.retry | Direct | Reintentos |
| logiandes.resume | Direct | Retorno a cola principal |
| logiandes.dlx | Direct | Mensajes no procesables |

## Eventos

| Evento | Productor | Consumidores |
|---|---|---|
| pedido.creado.v1 | Pedidos | Rastreo, Orquestador |
| pedido.confirmado.v1 | Orquestador | Rastreo, Facturación, Notificaciones |
| pedido.cancelado.v1 | Orquestador | Rastreo, Notificaciones |
| credito.reservado.v1 | Crédito | Orquestador |
| credito.rechazado.v1 | Crédito | Orquestador |
| credito.liberado.v1 | Crédito | Orquestador |
| vehiculo.asignado.v1 | Despacho | Orquestador |
| vehiculo.no_disponible.v1 | Despacho | Orquestador |
| vehiculo.liberado.v1 | Despacho | Orquestador |

## Comandos

| Comando | Productor | Consumidor |
|---|---|---|
| credito.reservar.v1 | Orquestador | Crédito |
| credito.liberar.v1 | Orquestador | Crédito |
| vehiculo.asignar.v1 | Orquestador | Despacho |
| vehiculo.liberar.v1 | Orquestador | Despacho |

## Contratos específicos

Los esquemas JSON se encuentran en:

services/schemas/v1/

El esquema común se encuentra en:

services/schemas/message-v1.json

Los contratos utilizan JSON Schema Draft 2020-12.

## Versionado

- La versión actual es v1.
- Los cambios incompatibles deberán generar
  una nueva versión del contrato.
- Las versiones deberán coexistir durante
  los procesos de migración.
- Cada consumidor deberá identificar los tipos
  de mensajes que puede procesar.

## Garantías de entrega

- Mensajes persistentes.
- Publisher Confirms.
- Transactional Outbox.
- ACK manual posterior al commit.
- Idempotencia mediante Inbox.
- Entrega al menos una vez.
- Correlación mediante pedido_id.

## Gestión de errores

Cada dominio dispone de:

- Cola principal.
- Cola de reintento de 5 segundos.
- Cola de reintento de 30 segundos.
- Cola de reintento de 120 segundos.
- Dead Letter Queue.

## Validación experimental

| Indicador | Resultado |
|---|---:|
| Contratos JSON | 13 |
| Eventos | 9 |
| Comandos | 4 |
| Mensajes evaluados | 90426 |
| Mensajes válidos | 90426 |
| Mensajes inválidos | 0 |

La validación corresponde a una consulta realizada
durante el procesamiento de la carga definitiva.

Los consumidores utilizan actualmente el esquema
genérico. Los contratos específicos se validan
mediante una prueba independiente.

## Evidencia

evidencias/tarea5/E528-contratos-json.txt

## Scripts relacionados

- services/scripts/generate_contracts.py
- services/tests/test_contracts.py
- messaging/scripts/generate_definitions.py
- messaging/definitions/definitions.json


## Validación definitiva

Fecha: 2026-12-13.

| Indicador | Resultado |
|---|---:|
| Contratos JSON | 13 |
| Mensajes de pruebas funcionales | 28 |
| Mensajes de prueba piloto | 620 |
| Mensajes de prueba definitiva | 93000 |
| Total de mensajes evaluados | 93648 |
| Mensajes válidos | 93648 |
| Mensajes inválidos | 0 |

Evidencia:

evidencias/tarea5/E531-validacion-final-contratos.txt

