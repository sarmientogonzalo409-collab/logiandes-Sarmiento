# LogiAndes - Tarea 4
## Almacenamiento distribuido, seguridad y recuperación

**Autor:** Gonzalo Sarmiento

## 1. Objetivo

Implementar una arquitectura de almacenamiento
distribuido compatible con S3, incorporando
alta disponibilidad, cifrado, gestión de claves,
control de acceso y recuperación de respaldos
de PostgreSQL.

## 2. Componentes de la arquitectura

| Componente | Función |
|---|---|
| MinIO | Almacenamiento distribuido de objetos |
| HAProxy | Balanceo de acceso al almacenamiento |
| Vault | Almacenamiento y gestión de secretos |
| KES | Servicio de gestión de claves criptográficas |
| PostgreSQL | Persistencia de datos transaccionales |
| Patroni | Alta disponibilidad de PostgreSQL |
| etcd | Coordinación del clúster PostgreSQL |
| pgBackRest | Respaldo y recuperación de PostgreSQL |
| Cron | Automatización de respaldos |
| Docker Compose | Despliegue de servicios |

## 3. Almacenamiento distribuido

La arquitectura incorpora cuatro nodos MinIO:

- minio1
- minio2
- minio3
- minio4

El acceso al almacenamiento se realiza mediante
el servicio s3-storage, implementado con HAProxy.

Se realizaron pruebas de tolerancia a fallos,
lectura, escritura y verificación de integridad
durante la indisponibilidad de un nodo.

## 4. Seguridad

La solución incorpora:

- Comunicación mediante TLS.
- Control de acceso basado en políticas IAM.
- Principio de mínimo privilegio.
- Cifrado del lado del servidor SSE-KMS.
- Gestión de claves mediante KES y Vault.
- Rotación de claves criptográficas.
- Persistencia de claves en Vault.
- Cifrado AES-256-CBC mediante pgBackRest.
- Exclusión de credenciales y secretos de Git.

## 5. Gestión de claves

Vault utiliza almacenamiento persistente Raft
y mecanismo de sellado Shamir.

Configuración validada:

- Versión: 1.20.4.
- Fragmentos de desellado: 5.
- Umbral de desellado: 3.

KES utiliza Vault como servicio de gestión
y almacenamiento de claves.

La rotación de claves fue evaluada mediante
pruebas de cifrado y recuperación de objetos.

## 6. Repositorios de respaldo

| Parámetro | repo1 | repo2 |
|---|---|---|
| Tecnología | MinIO original | MinIO distribuido |
| Bucket | logiandes-backups | pg-backups |
| Endpoint | minio | s3-storage |
| Protocolo | S3 | S3 |
| Cifrado pgBackRest | AES-256-CBC | AES-256-CBC |
| Verificación TLS | Habilitada | Habilitada |
| Retención full | 2 | 2 |
| Retención diff | 7 | 7 |

La integración conserva el repositorio original
e incorpora un segundo destino de respaldo
sobre el almacenamiento distribuido.

## 7. Automatización de respaldos

El script data/scripts/backup.sh identifica
automáticamente el nodo primario de PostgreSQL
mediante Patroni.

Posteriormente ejecuta el respaldo de forma
secuencial en repo1 y repo2.

Programación:

- Domingo a las 02:00: respaldo completo.
- Lunes a sábado a las 02:00: diferencial.

El script devuelve un código de salida distinto
de cero si alguno de los respaldos falla.

La política de retención se encuentra documentada
en POLITICA_RETENCION.md.

## 8. Prueba de respaldo automatizado

Fecha: 7 de diciembre de 2026.

Nodo primario: pg2.

| Indicador | repo1 | repo2 |
|---|---|---|
| Resultado | Exitoso | Exitoso |
| Tipo | Diferencial | Diferencial |
| Duración | 3,263 s | 2,708 s |
| Datos diferenciales | 938,6 KB | 554,6 KB |
| Espacio del respaldo | 175,9 KB | 119 KB |

Código de salida del script: 0.

Durante esta prueba se deshabilitó temporalmente
la expiración automática de respaldos.

Posteriormente se retiró dicha opción.

Los tiempos corresponden a una ejecución
experimental y no representan un benchmark
comparativo entre ambas arquitecturas.

## 9. Restauración desde repo2

La restauración se ejecutó en una instancia
PostgreSQL aislada del clúster original.

Tabla evaluada: public.pedidos_conf.

| Indicador | Resultado |
|---|---|
| Registros originales | 2681 |
| Registros restaurados | 2681 |
| Diferencia | 0 |
| Integridad SHA-256 | Coincidente |
| Validación funcional | Exitosa |

SHA-256 original y restaurado:

fbf86f2d15030568d39bf0dbcbdb3ec1cf2a3b6e088e3b13db1430a4c84f4897

La igualdad del hash demuestra la coincidencia
del contenido evaluado mediante el procedimiento
de validación utilizado.

## 10. Recuperación después de reinicio

Después de reiniciar el entorno Docker,
Vault puede permanecer sellado.

Esto impide la autenticación de KES y afecta
la disponibilidad del almacenamiento cifrado.

Procedimiento desde la raíz del repositorio:

1. Consultar el estado de Vault:

   docker exec logiandes-storage-vault-1 vault status

2. Desellar Vault mediante el script autorizado:

   bash storage/scripts/unseal_vault.sh

3. Verificar los contenedores:

   docker ps

4. Consultar el estado de Patroni:

   docker exec logiandes-data-pg1-1 \
   patronictl -c /etc/patroni/patroni.yml list

5. Identificar el nodo primario y consultar
   ambos repositorios mediante pgBackRest.

KES y los cuatro nodos MinIO se recuperaron
automáticamente después del desellado de Vault
durante la prueba posterior al reinicio.

No se deben reinicializar Vault, eliminar
volúmenes ni regenerar claves existentes.

## 11. Estructura del proyecto

- compose.yaml: almacenamiento distribuido.
- compose.haproxy.yaml: balanceo de acceso.
- compose.vault.yaml: servicio Vault.
- compose.kes.yaml: servicio KES.
- compose.kms.yaml: integración criptográfica.
- haproxy/: configuración del balanceador.
- policies/: políticas de acceso.
- scripts/: procedimientos y pruebas.
- vault/: configuración de Vault.
- kes/: configuración de KES.
- evidencias/: originales locales privados.
- evidencias-tarea4/: evidencias para entrega.
- POLITICA_RETENCION.md: política de respaldos.

## 12. Limitaciones

La arquitectura corresponde a un laboratorio
académico ejecutado sobre Docker y WSL.

Los repositorios poseen separación lógica,
pero no separación geográfica.

Vault representa una dependencia operativa
del almacenamiento cifrado.

La configuración Raft de Vault no demuestra
por sí sola alta disponibilidad multinodo.

La ejecución automatizada depende de que
WSL, Docker y cron permanezcan disponibles.

La expiración automática no fue evaluada
en la última prueba controlada.

## 13. Evidencias

Los resultados experimentales se encuentran
documentados en evidencias-tarea4/.

Se conservan localmente los archivos originales.

Las copias destinadas a publicación deben pasar
una revisión de seguridad para evitar divulgar
credenciales, tokens o material criptográfico.


## 14. Configuración detallada del almacenamiento

### Nodos MinIO

| Nodo | Dirección IP | Puerto |
|---|---|---|
| minio1 | 10.0.21.41 | 9000 |
| minio2 | 10.0.21.42 | 9000 |
| minio3 | 10.0.21.43 | 9000 |
| minio4 | 10.0.21.44 | 9000 |

### Erasure Coding

- Cuatro nodos de almacenamiento.
- Un disco por nodo.
- Un pool de almacenamiento.
- Un erasure set.
- Erasure stripe size: 4.
- Paridad estándar: EC:2.
- Paridad RRS: EC:1.
- Optimización orientada a disponibilidad.

### Balanceo de carga

- Servicio: s3-storage.
- Tecnología: HAProxy.
- Modo: TCP.
- Puerto: 9000.
- Algoritmo: Round Robin.
- Health check: TCP.
- Intervalo de verificación: 2 segundos.
- Fall: 2.
- Rise: 2.
- Máximo de conexiones configurado: 1024.

### Buckets

| Bucket | Versionado | Cuota |
|---|---|---|
| pg-backups | Habilitado | 4.7 GiB |
| documentos | Habilitado | 1.9 GiB |
| evidencias | Deshabilitado | 1.9 GiB |
| pruebas-ha | No verificado | No verificada |

### Diagrama de arquitectura

Consultar:

../diagramas/arquitectura-storage-tarea4.mmd

### Evidencias de configuración

- E06: Estado del clúster distribuido.
- E07: Configuración de paridad.
- E20: Buckets creados.
- E21: Configuración de versionado.
- E22: Cuotas de almacenamiento.

