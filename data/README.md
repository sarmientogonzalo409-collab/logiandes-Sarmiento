# LogiAndes - Entregable 3

## Información académica

- Estudiante: Gonzalo Sarmiento.
- Fecha: 2026-12-06.
- Ruta A: PostgreSQL + Patroni + etcd.
- Estado: Experimentación técnica completada.

## Tecnologías

- PostgreSQL 16.15.
- Patroni 4.1.5.
- etcd 3.5.21.
- HAProxy 3.0.
- pgBackRest 2.50.
- MinIO.
- Docker Compose sobre WSL.
- TLS y SCRAM-SHA-256.

## Arquitectura

| Componente | Dirección |
|---|---|
| Red APP | 10.0.11.0/24 |
| Red DATA | 10.0.21.0/24 |
| HAProxy | 10.0.21.10 |
| pg1 | 10.0.21.11 |
| pg2 | 10.0.21.12 |
| pg3 | 10.0.21.13 |
| etcd1 | 10.0.21.21 |
| etcd2 | 10.0.21.22 |
| etcd3 | 10.0.21.23 |
| MinIO | 10.0.21.30 |

Los roles de PostgreSQL son administrados
dinámicamente mediante Patroni.

HAProxy proporciona los endpoints RW 5432 y RO 5433.

## Configuración final

- synchronous_mode: quorum
- synchronous_mode_strict: true
- synchronous_node_count: 1
- synchronous_commit: on

## Archivos de implementación

- compose.yaml
- compose.postgres.yaml
- compose.haproxy.yaml
- compose.backup.yaml
- compose.pgbackrest.yaml
- compose.pitr.yaml
- patroni/patroni.yml
- pgbackrest/pgbackrest.conf
- scripts/failover_test.sh
- scripts/writer_ha.py
- scripts/analyze_failover.py

## Preparación del laboratorio

Se requiere Docker Compose, imágenes locales,
certificados TLS y variables de entorno.

Las credenciales y llaves privadas no deben
publicarse en el repositorio.

Desde el directorio data, validar los archivos:

    docker compose \
      -f compose.yaml \
      -f compose.postgres.yaml \
      -f compose.haproxy.yaml \
      -f compose.backup.yaml \
      -f compose.pgbackrest.yaml \
      -f compose.pitr.yaml \
      config --quiet

Una vez preparados los requisitos, iniciar los
servicios principales mediante los archivos Compose,
excluyendo compose.pitr.yaml hasta necesitar PITR.

No utilizar --remove-orphans cuando se ejecuten
subconjuntos de archivos Compose.

## Validación del clúster

    docker exec logiandes-data-pg1-1 patronictl \
      -c /etc/patroni/patroni.yml list

## Experimentos

Configurar y verificar el modo correspondiente
antes de ejecutar cada prueba.

    bash scripts/failover_test.sh ASYNC
    bash scripts/failover_test.sh SYNC
    bash scripts/failover_test.sh QUORUM

Los argumentos identifican el experimento,
pero no cambian el modo de replicación.

Estas pruebas provocan la caída del primario.
Ejecutar exclusivamente en laboratorio y recuperar
el clúster antes de iniciar otro experimento.

## Resultados

| Indicador | ASYNC | SYNC | QUORUM |
|---|---:|---:|---:|
| RTO (s) | 23.833 | 21.437 | 26.090 |
| ACK confirmados | 427 | 438 | 415 |
| ACK perdidos | 0 | 0 | 0 |
| Operaciones fallidas | 84 | 59 | 96 |
| p95 baseline SQL (ms) | 33.076 | 31.244 | 29.944 |
| p95 failover SQL (ms) | 30.640 | 32.078 | 30.123 |

## Respaldos

- Repositorio S3 compatible mediante MinIO.
- Cifrado AES-256-CBC.
- Archivado continuo de WAL.
- Respaldos completos y diferenciales.
- Retención de dos respaldos completos.
- Retención diferencial configurada en siete.
- Verificación TLS.

## Restauración PITR

Experimento: PITR-1796599846.

Respaldo: 20261206-232618F.

Timeline: 7.

Punto objetivo UTC:
2026-12-06 23:31:15.628805+00.

Procedimiento:

1. Verificar el respaldo.
2. Crear el contenedor PITR independiente.
3. Insertar 100 registros de prueba.
4. Registrar las referencias y el objetivo temporal.
5. Eliminar los registros de prueba.
6. Verificar el archivado WAL.
7. Restaurar mediante pgBackRest.
8. Iniciar PostgreSQL sin Patroni.
9. Verificar el estado pausado.
10. Comparar las referencias recuperadas.

Comando histórico de restauración:

    docker exec -u postgres logiandes-data-pitr-1 \
      pgbackrest \
      --stanza=logiandes \
      --set=20261206-232618F \
      --type=time \
      --target="2026-12-06 23:31:15.628805+00" \
      --target-timeline=7 \
      --target-action=pause \
      restore

Ejecutar únicamente sobre un volumen independiente,
preparado y vacío.

Los parámetros corresponden al experimento histórico.
El respaldo puede expirar por la política de retención.

PostgreSQL debe iniciarse sin conexiones TCP,
sin replicación desde el primario y sin archivado
hacia el repositorio original.

## Resultados PITR

| Indicador | Resultado |
|---|---:|
| Pedidos antes del borrado | 2781 |
| Pedidos después del borrado | 2681 |
| Pedidos restaurados | 2781 |
| Registros recuperados | 100 |
| Registros perdidos de prueba | 0 |
| Coincidencia de referencias | 100% |
| Intervalo registrado de copia | 17.669 s |
| Pausa manual | 81.080 s |
| Arranque y validación | 46.855 s |
| Tiempo total del procedimiento | 145.604 s |

La distancia temporal entre el objetivo PITR y
el borrado fue de 71.451186 segundos.

El tiempo total incluye pausas manuales.
La pérdida efectiva de registros y la distancia
temporal al incidente son indicadores diferentes.

## Decisión arquitectónica

Se seleccionó replicación síncrona estricta
por quórum ANY 1.

Consultar:
[ADR-0004](../adr/0004-modo-de-replicacion.md).

## Evidencias

- evidencias/ASYNC-1796514425/
- evidencias/SYNC-1796596182/
- evidencias/QUORUM-1796599006/
- evidencias/E12B_Comparacion_Baselines.txt
- evidencias/E13X_Resultados_Finales_PITR.txt
- evidencias/E13Y_Validacion_Aislamiento_PITR.txt
- evidencias/E13Z_Cluster_Final_Post_PITR.txt

## Limitaciones

- Laboratorio local mediante Docker sobre WSL.
- No se validó PostgreSQL distribuido en Azure.
- HAProxy y MinIO son puntos únicos de fallo.
- Las mediciones SQL no equivalen a latencia API.
- Un experimento de failover por modalidad.
- QUORUM estricto puede bloquear escrituras.
- PITR validado en modo solo lectura.
- No se evaluó el retorno a producción.
- La distancia objetivo-incidente PITR supera 60 s.
- No se garantiza pérdida cero en todos los fallos.
