# LogiAndes - Política de retención de respaldos

## 1. Objetivo

Garantizar la disponibilidad, integridad y recuperación
de la información almacenada en PostgreSQL mediante
respaldos automatizados, cifrados y almacenados en
dos repositorios independientes a nivel lógico.

## 2. Alcance

- Clúster PostgreSQL administrado mediante Patroni.
- pgBackRest 2.50.
- repo1: almacenamiento MinIO original.
- repo2: almacenamiento MinIO distribuido.
- Archivado de registros WAL.
- Gestión criptográfica mediante KES y Vault en repo2.

## 3. Programación de respaldos

| Tipo | Frecuencia | Hora | Destino |
|---|---|---|---|
| Completo | Domingo | 02:00 | repo1 y repo2 |
| Diferencial | Lunes a sábado | 02:00 | repo1 y repo2 |

La programación utiliza cron y la hora del sistema.

El script data/scripts/backup.sh identifica
automáticamente el nodo primario mediante Patroni
y ejecuta los respaldos en ambos repositorios.

## 4. Parámetros de retención

| Parámetro | repo1 | repo2 |
|---|---|---|
| Tipo de almacenamiento | S3 | S3 |
| Retention full | 2 | 2 |
| Retention diff | 7 | 7 |

La configuración se encuentra en:

data/pgbackrest/pgbackrest-tarea4.conf

La retención se establece por cantidad de respaldos,
no directamente por días.

Los respaldos completos también se contabilizan
en el límite de retención diferencial de pgBackRest.

La conservación efectiva depende de la ejecución
exitosa de los respaldos y de sus dependencias.

## 5. Archivado WAL

Los registros WAL complementan los respaldos físicos
y permiten la recuperación a puntos en el tiempo.

Su conservación y expiración se gestionan mediante
pgBackRest de acuerdo con la cadena de respaldos
y los parámetros efectivos de retención.

## 6. Seguridad de respaldos

- Cifrado AES-256-CBC mediante pgBackRest.
- Verificación de certificados TLS.
- Cifrado SSE-KMS en el almacenamiento distribuido.
- Gestión de claves mediante KES y Vault.
- Control de acceso mediante políticas IAM.
- Aplicación del principio de mínimo privilegio.
- Exclusión de credenciales del repositorio Git.

## 7. Expiración de respaldos

La expiración de respaldos se administra mediante
pgBackRest.

Durante las pruebas controladas se utilizó
temporalmente --no-expire-auto para evitar la
eliminación de respaldos anteriores.

La opción temporal fue retirada posteriormente
para mantener el comportamiento normal de retención.

No se deben eliminar manualmente los objetos
de respaldo sin evaluar sus dependencias.

## 8. Recuperación después de reinicio

Vault utiliza sellado Shamir con cinco fragmentos
y un umbral de tres para el desellado.

Después de reiniciar la infraestructura se debe:

1. Verificar el estado de Vault.
2. Desellar Vault mediante el procedimiento autorizado.
3. Confirmar la disponibilidad de KES.
4. Verificar los cuatro nodos de MinIO.
5. Confirmar el acceso a ambos repositorios.
6. Revisar el estado de PostgreSQL y Patroni.

No se deben inicializar nuevamente Vault ni
eliminar los volúmenes persistentes.

## 9. Validación de la recuperación

La restauración desde repo2 permitió recuperar
2.681 registros de la tabla public.pedidos_conf.

SHA-256 original y restaurado:

fbf86f2d15030568d39bf0dbcbdb3ec1cf2a3b6e088e3b13db1430a4c84f4897

Resultado: contenido idéntico.

El 7 de diciembre de 2026 se validó la ejecución
del respaldo diferencial en ambos repositorios.

- repo1: ejecución exitosa en 3,263 segundos.
- repo2: ejecución exitosa en 2,708 segundos.
- Código de salida del script: 0.

## 10. Evidencias relacionadas

- E117: Conteo original.
- E118: Conteo restaurado.
- E119: Validación funcional.
- E120: Integridad SHA-256.
- E121: Programación de respaldos.
- E122: Estado del servicio cron.
- E123: Recuperación de Vault.
- E124: Contenedores recuperados.
- E125: Disponibilidad de repo1.
- E126: Disponibilidad de repo2.
- E127: Respaldo automatizado en ambos repositorios.

## 11. Limitaciones

La disponibilidad de repo2 depende del funcionamiento
de Vault, KES y MinIO.

La ejecución programada depende de que el entorno
WSL, Docker y cron se encuentren activos.

La separación lógica de los repositorios no equivale
a una separación geográfica ni garantiza protección
frente a la pérdida completa del equipo anfitrión.

La prueba de respaldo diferencial se ejecutó
manualmente mediante el mismo script utilizado
por cron. La expiración automática no fue probada
durante esta ejecución.

