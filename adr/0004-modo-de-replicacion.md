# ADR-0004: Modo de replicación PostgreSQL

- **Estado:** Aceptado y validado experimentalmente en laboratorio.
- **Fecha:** 2026-12-06
- **Responsable:** Gonzalo Sarmiento

## Contexto

LogiAndes requiere garantizar la disponibilidad,
durabilidad y recuperación de los pedidos confirmados.

Los objetivos del servicio transaccional son:

- RTO menor o igual a 30 minutos.
- RPO menor o igual a 1 minuto.
- Latencia p95 de API inferior a 400 ms.

Se implementó un clúster PostgreSQL 16.15 con
Patroni 4.1.5, etcd y HAProxy, compuesto por
un nodo primario y dos réplicas.

Se realizaron pruebas de carga, failover,
recuperación de antiguos primarios y restauración PITR.

## Alternativas consideradas

### Replicación asíncrona (ASYNC)

El primario confirma las transacciones sin esperar
la confirmación de las réplicas.

Ventajas:
- Menor dependencia de la latencia de replicación.
- Mayor disponibilidad de escritura.

Desventajas:
- Posible pérdida de transacciones confirmadas.
- RPO dependiente del retraso de replicación.

### Replicación síncrona por prioridad (SYNC)

El primario espera la confirmación de una réplica
síncrona seleccionada según prioridad.

Ventajas:
- Mayor protección de las transacciones confirmadas.
- Reducción del riesgo de pérdida de información.

Desventajas:
- Dependencia de la réplica síncrona seleccionada.
- Posibles interrupciones durante su sustitución.

### Replicación síncrona por quórum (QUORUM)

El primario espera la confirmación de al menos
una de las réplicas síncronas elegibles.

Ventajas:
- Mayor flexibilidad en la confirmación.
- Protección de los pedidos confirmados.
- Menor dependencia de una réplica específica.

Desventajas:
- Mayor complejidad operativa.
- Posible bloqueo de escrituras cuando ninguna
  réplica síncrona elegible está disponible.

## Decisión

Adoptar replicación síncrona estricta por quórum
ANY 1 para la base de datos transaccional.

Configuración de Patroni:

- synchronous_mode: quorum
- synchronous_mode_strict: true
- synchronous_node_count: 1
- synchronous_commit: on

Patroni administrará dinámicamente las réplicas
síncronas y la promoción de nuevos primarios.

La decisión prioriza la durabilidad de los pedidos
confirmados frente a la disponibilidad absoluta
de escritura.

## Resultados experimentales

| Indicador | ASYNC | SYNC | QUORUM |
|---|---:|---:|---:|
| RTO (s) | 23.833 | 21.437 | 26.090 |
| ACK perdidos | 0 | 0 | 0 |
| Transacciones confirmadas | 427 | 438 | 415 |
| p95 baseline SQL (ms) | 33.076 | 31.244 | 29.944 |
| p95 failover SQL (ms) | 30.640 | 32.078 | 30.123 |

Los tres experimentos cumplieron los objetivos
observados de RTO y RPO para la carga evaluada.

No se observaron pérdidas de transacciones
confirmadas. Este resultado no garantiza ausencia
de pérdidas en todos los escenarios.

Las mediciones SQL no equivalen directamente
a la latencia extremo a extremo de la API.

## Restauración PITR

Se implementó pgBackRest 2.50 con almacenamiento
S3 compatible mediante MinIO, cifrado AES-256-CBC
y archivado continuo de WAL.

Resultados obtenidos:

- Experimento: PITR-1796599846.
- Respaldo: 20261206-232618F.
- Timeline: 7.
- Tiempo registrado de copia: 17.669 segundos.
- Pausa manual: 81.080 segundos.
- Arranque y validación: 46.855 segundos.
- Tiempo total: 145.604 segundos.
- Pedidos antes del borrado: 2781.
- Pedidos después del borrado: 2681.
- Pedidos restaurados: 2781.
- Registros recuperados: 100 de 100.
- Registros de prueba perdidos: 0.
- Coincidencia exacta de referencias: 100%.
- Distancia del objetivo al borrado: 71.451186 s.
- Distancia de la última transacción al objetivo:
  22.846371 segundos.

La recuperación se realizó en un contenedor
independiente, sin sobrescribir los volúmenes
del clúster original.

La instancia restaurada permaneció en modo
de solo lectura y recuperación pausada.

El tiempo total incluye pausas manuales.

No se observaron pérdidas de registros de prueba,
aunque la distancia temporal entre el objetivo
y el incidente supera los 60 segundos.

## Consecuencias positivas

- Mayor protección de los pedidos confirmados.
- Conmutación automatizada mediante Patroni.
- Acceso mediante HAProxy.
- Flexibilidad en la selección de réplicas.
- Recuperación independiente ante errores lógicos.
- Configuración reproducible mediante Docker Compose.

## Riesgos y limitaciones

- Posible bloqueo de escrituras cuando no existe
  una réplica síncrona elegible.
- Dependencia de la disponibilidad de etcd.
- La replicación no sustituye los respaldos.
- La reincorporación de antiguos primarios puede
  requerir intervención manual.
- Se realizó un experimento por modalidad.
- Las pruebas se ejecutaron mediante Docker sobre WSL.
- No se validó la distribución real de PostgreSQL
  en distintas zonas de disponibilidad de Azure.
- HAProxy y MinIO constituyen puntos únicos de fallo
  dentro del laboratorio.
- No se evaluó el retorno a producción desde PITR.
- No se validó la latencia extremo a extremo de API.

## Cumplimiento y controles

- Monitorear el estado y retraso de replicación.
- Verificar el archivado continuo de WAL.
- Mantener respaldos completos y diferenciales.
- Ejecutar pruebas periódicas de restauración.
- Documentar procedimientos de failover y rejoin.
- Evaluar fallos simultáneos de componentes.
- Repetir pruebas con cargas representativas.
- Validar la arquitectura distribuida en Azure
  antes de una implementación productiva.

## Relación con decisiones anteriores

Este ADR complementa:

- ADR-002: Estrategia de recuperación ante desastres.
- ADR-003: Modelo de despliegue.
- ADR-004: Implementación de infraestructura en Azure.

La numeración 0004 mantiene el nombre solicitado
para la Tarea 3 sin reemplazar decisiones anteriores.

## Referencias

- https://patroni.readthedocs.io/en/latest/replication_modes.html
- https://patroni.readthedocs.io/en/latest/dynamic_configuration.html
- https://www.postgresql.org/docs/16/warm-standby.html
- https://pgbackrest.org/user-guide.html

## Evidencias

- data/evidencias/ASYNC-1796514425/
- data/evidencias/SYNC-1796596182/
- data/evidencias/QUORUM-1796599006/
- data/evidencias/E12B_Comparacion_Baselines.txt
- data/evidencias/E13X_Resultados_Finales_PITR.txt
- data/evidencias/E13Y_Validacion_Aislamiento_PITR.txt
- data/evidencias/E13Z_Cluster_Final_Post_PITR.txt
