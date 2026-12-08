# ADR-0005: Residencia de datos, almacenamiento distribuido y gestión de claves

- **Estado:** Aceptado y validado experimentalmente en laboratorio.
- **Fecha:** 2026-12-07
- **Responsable:** Gonzalo Sarmiento

## Contexto

LogiAndes requiere garantizar la disponibilidad,
integridad, confidencialidad y recuperación de
la información almacenada.

La arquitectura implementada en la Tarea 3
incorpora PostgreSQL, Patroni, etcd, HAProxy
y pgBackRest con almacenamiento compatible S3.

El repositorio original utiliza una instancia
MinIO que representa un punto único de fallo
para dicho almacenamiento.

Los objetivos de continuidad definidos
previamente son:

- RTO menor o igual a 30 minutos.
- RPO menor o igual a 1 minuto.
- Latencia p95 de API inferior a 400 ms.

La Tarea 4 busca complementar esta arquitectura
mediante almacenamiento distribuido, gestión
centralizada de claves y un segundo repositorio
de respaldos.

## Alternativas consideradas

### Almacenamiento MinIO de nodo único

Mantener el almacenamiento original mediante
una única instancia MinIO.

Ventajas:
- Menor complejidad operativa.
- Menor consumo de recursos.
- Facilidad de configuración y mantenimiento.

Desventajas:
- Punto único de fallo.
- Dependencia de una sola instancia.
- Menor tolerancia a fallos del almacenamiento.

### Almacenamiento distribuido sin KMS externo

Implementar varios nodos MinIO con mecanismos
de redundancia y gestión de acceso.

Ventajas:
- Mayor tolerancia a fallos de nodos.
- Distribución de los objetos.
- Capacidad de crecimiento.

Desventajas:
- Mayor complejidad de administración.
- Ausencia de gestión centralizada externa
  de claves criptográficas.
- Menor separación entre almacenamiento
  y gestión criptográfica.

### Almacenamiento distribuido con KES y Vault

Implementar MinIO distribuido con HAProxy,
cifrado SSE-KMS y gestión centralizada de
claves mediante KES y Vault.

Ventajas:
- Tolerancia a fallos de nodos.
- Separación de responsabilidades.
- Gestión centralizada de claves.
- Control de acceso mediante IAM.
- Posibilidad de rotación de claves.
- Integración con pgBackRest.

Desventajas:
- Mayor complejidad operativa.
- Dependencia de KES y Vault.
- Necesidad de procedimientos de recuperación.
- Mayor consumo de recursos.

## Decisión

Adoptar almacenamiento distribuido compatible
con S3 mediante cuatro nodos MinIO.

Utilizar HAProxy como punto de acceso al
almacenamiento distribuido.

Incorporar KES y Vault para gestionar las
claves utilizadas en el cifrado SSE-KMS.

Mantener el repositorio original de pgBackRest
e incorporar un segundo repositorio sobre
MinIO distribuido.

Componentes seleccionados:

- MinIO distribuido: cuatro nodos.
- HAProxy: endpoint s3-storage.
- Vault: versión 1.20.4.
- Vault: almacenamiento persistente Raft.
- Vault: mecanismo de sellado Shamir.
- KES: integración criptográfica con Vault.
- pgBackRest: versión 2.50.
- PostgreSQL: clúster existente con Patroni.
- Docker Compose: despliegue reproducible.

La decisión prioriza la protección de los
datos y la tolerancia a fallos, aceptando
una mayor complejidad de operación.

## Seguridad del almacenamiento

Implementar los siguientes controles:

- Comunicación cifrada mediante TLS.
- Políticas IAM diferenciadas.
- Principio de mínimo privilegio.
- Versionado y cuotas de almacenamiento.
- Cifrado del lado del servidor SSE-KMS.
- Gestión de claves mediante KES y Vault.
- Rotación de claves criptográficas.
- Cifrado AES-256-CBC de pgBackRest.
- Exclusión de secretos del repositorio Git.

Las credenciales y el material criptográfico
se mantienen fuera del código versionado.

## Estrategia de respaldos

| Característica | repo1 | repo2 |
|---|---|---|
| Tecnología | MinIO original | MinIO distribuido |
| Bucket | logiandes-backups | pg-backups |
| Endpoint | minio | s3-storage |
| Protocolo | S3 | S3 |
| Cifrado | AES-256-CBC | AES-256-CBC |
| Verificación TLS | Sí | Sí |
| Retención full | 2 | 2 |
| Retención diff | 7 | 7 |

El script backup.sh identifica automáticamente
el nodo primario mediante Patroni y ejecuta
respaldos en ambos repositorios.

Programación:

- Respaldo completo: domingo a las 02:00.
- Respaldo diferencial: lunes a sábado a las 02:00.

La retención y expiración son administradas
mediante pgBackRest.

Los valores de retención corresponden a
cantidades de respaldos, no a días.

## Resultados experimentales

Se realizaron pruebas relacionadas con:

- Disponibilidad del almacenamiento distribuido.
- Interrupción controlada de un nodo MinIO.
- Lectura y escritura durante la degradación.
- Integridad posterior a la recuperación.
- Políticas IAM.
- Cifrado SSE-KMS.
- Persistencia de claves.
- Rotación de claves.
- Integración de pgBackRest con repo2.
- Restauración en una instancia aislada.

### Restauración desde repo2

Tabla evaluada: public.pedidos_conf.

| Indicador | Resultado |
|---|---:|
| Registros originales | 2681 |
| Registros restaurados | 2681 |
| Diferencia de registros | 0 |
| Validación funcional | Exitosa |
| Coincidencia SHA-256 | Sí |

SHA-256 original:

fbf86f2d15030568d39bf0dbcbdb3ec1cf2a3b6e088e3b13db1430a4c84f4897

SHA-256 restaurado:

fbf86f2d15030568d39bf0dbcbdb3ec1cf2a3b6e088e3b13db1430a4c84f4897

La coincidencia de hashes demuestra la
igualdad del contenido evaluado.

La restauración se realizó en una instancia
independiente del clúster original.

### Respaldo automatizado

Fecha: 2026-12-07.

Nodo primario identificado: pg2.

| Indicador | repo1 | repo2 |
|---|---:|---:|
| Duración (s) | 3.263 | 2.708 |
| Datos diferenciales (KB) | 938.6 | 554.6 |
| Espacio del respaldo (KB) | 175.9 | 119 |
| Resultado | Exitoso | Exitoso |

Código de salida del script: 0.

La prueba se realizó mediante el mismo script
utilizado por cron, deshabilitando temporalmente
la expiración automática.

La opción temporal fue retirada al finalizar.

Las mediciones corresponden a una ejecución
experimental y no constituyen una comparación
estadística del rendimiento de ambos repositorios.

## Recuperación posterior a reinicio

Durante el reinicio del entorno se identificó
que Vault permanecía sellado.

KES presentó un error HTTP 503 durante
la autenticación mediante AppRole.

Los cuatro nodos MinIO también presentaron
reinicios continuos.

Vault utiliza cinco fragmentos de desellado
con un umbral de tres.

Después de ejecutar unseal_vault.sh:

- Vault quedó desellado y activo.
- KES recuperó su funcionamiento.
- Los cuatro nodos MinIO iniciaron automáticamente.
- Ambos repositorios reportaron status: ok.
- PostgreSQL mantuvo su replicación por quórum.

Este comportamiento demuestra la necesidad
de incorporar el procedimiento de desellado
al proceso de recuperación operativa.

## Consecuencias positivas

- Mayor tolerancia a fallos de almacenamiento.
- Gestión centralizada de claves criptográficas.
- Protección de los respaldos mediante cifrado.
- Separación lógica de los repositorios.
- Automatización de respaldos en dos destinos.
- Recuperación independiente del clúster original.
- Validación de integridad mediante SHA-256.
- Configuración reproducible con Docker Compose.
- Conservación de la arquitectura de la Tarea 3.

## Riesgos y limitaciones

- Dependencia de Vault y KES.
- Necesidad de desellado después de reinicios.
- HAProxy constituye un punto único de acceso.
- Vault no cuenta con alta disponibilidad
  multinodo demostrada en este laboratorio.
- Los componentes comparten el equipo anfitrión.
- No existe separación geográfica demostrada.
- La replicación no sustituye los respaldos.
- El versionado no garantiza inmutabilidad.
- La expiración automática no fue evaluada
  durante la última prueba controlada.
- La ejecución mediante cron depende de la
  disponibilidad de WSL y Docker.
- No se validaron fallos simultáneos de varios
  componentes en todos los escenarios posibles.
- No se midió nuevamente el RTO, RPO ni la
  latencia extremo a extremo de la API.

## Cumplimiento y controles

- Monitorear la disponibilidad de MinIO.
- Verificar periódicamente el estado de Vault.
- Monitorear la disponibilidad de KES.
- Mantener políticas IAM de mínimo privilegio.
- Proteger los fragmentos de desellado.
- Conservar respaldos protegidos de Vault.
- Gestionar el ciclo de vida de las claves.
- No eliminar claves necesarias para descifrar
  objetos y respaldos históricos.
- Verificar el archivado continuo de WAL.
- Revisar la ejecución programada de respaldos.
- Ejecutar pruebas periódicas de restauración.
- Verificar la retención efectiva de respaldos.
- Mantener evidencias de las pruebas realizadas.
- Evaluar una separación física y geográfica
  antes de una implementación productiva.

## Relación con decisiones anteriores

Este ADR complementa:

- ADR-002: Estrategia de recuperación ante desastres.
- ADR-003: Modelo de despliegue.
- ADR-004: Implementación de infraestructura en Azure.
- ADR-0004: Modo de replicación PostgreSQL.

La decisión no reemplaza la replicación
síncrona por quórum definida anteriormente.

## Documentación relacionada

- storage/README.md
- storage/POLITICA_RETENCION.md
- storage/evidencias-tarea4/README.md
- data/pgbackrest/pgbackrest-tarea4.conf
- data/scripts/backup.sh
- data/scripts/compose-tarea4.sh

## Referencias

- https://min.io/docs/
- https://min.io/docs/kes/
- https://developer.hashicorp.com/vault/docs
- https://pgbackrest.org/user-guide.html
- https://patroni.readthedocs.io/

## Evidencias

- E06: Estado del clúster distribuido.
- E13: Clúster degradado.
- E17: Clúster recuperado.
- E18: Integridad posterior a recuperación.
- E27B: Pruebas IAM validadas.
- E47: Validación criptográfica KES.
- E57: Pruebas de cifrado SSE-KMS.
- E64: Prueba de rotación de claves KMS.
- E108: Restauración desde repo2.
- E113: Aislamiento de instancia restaurada.
- E117: Conteo original.
- E118: Conteo restaurado.
- E119: Validación funcional.
- E120: Integridad SHA-256.
- E123: Recuperación de Vault.
- E124: Contenedores recuperados.
- E125: Disponibilidad de repo1.
- E126: Disponibilidad de repo2.
- E127: Respaldo automatizado en ambos repositorios.

Las evidencias se encuentran en:

storage/evidencias-tarea4/


## Residencia y soberanía de los datos

### Contexto regulatorio

LogiAndes procesa información relacionada con
clientes, entregas, facturación y pedidos.

Esta información puede contener datos personales
sujetos a la Ley Orgánica de Protección de Datos
Personales del Ecuador (LOPDP).

La ubicación de los datos debe considerar:

- Protección de datos personales.
- Soberanía y jurisdicción aplicable.
- Latencia de acceso.
- Costos de infraestructura.
- Continuidad del negocio.
- Recuperación ante desastres.
- Custodia de claves criptográficas.
- Transferencias internacionales.

### Alternativa A: Residencia exclusiva en Ecuador

Mantener documentos, evidencias, respaldos y claves
criptográficas dentro del territorio ecuatoriano.

Ventajas:
- Mayor control sobre la ubicación de los datos.
- Menor exposición a transferencias internacionales.
- Potencialmente menor latencia para usuarios locales.

Desventajas:
- Menor diversidad geográfica.
- Dependencia de proveedores nacionales.
- Posible incremento del costo de infraestructura.
- Necesidad de un segundo centro de datos nacional.

### Alternativa B: Residencia en nube extranjera

Alojar los datos en una región de nube internacional,
considerando Chile como región candidata.

Ventajas:
- Disponibilidad de servicios de infraestructura.
- Posibilidad de utilizar zonas de disponibilidad.
- Escalabilidad y automatización.

Desventajas:
- Dependencia de conectividad internacional.
- Costos asociados a almacenamiento y transferencia.
- Necesidad de evaluar la jurisdicción aplicable.
- Obligaciones relacionadas con transferencias
  internacionales de datos personales.

### Alternativa C: Esquema híbrido

Mantener los datos operativos y documentos principales
en Ecuador y disponer de copias de contingencia
cifradas en una ubicación geográfica independiente.

Ventajas:
- Equilibrio entre residencia y continuidad.
- Menor exposición de los datos operativos.
- Mayor protección frente a desastres del sitio.
- Flexibilidad para seleccionar proveedores.

Desventajas:
- Mayor complejidad de administración.
- Costos de almacenamiento y transferencia.
- Necesidad de gestionar la recuperación de claves.
- Obligaciones legales para copias internacionales.

### Decisión de residencia

Adoptar como arquitectura objetivo un esquema híbrido.

Los documentos y datos operativos principales
residirán preferentemente en Ecuador.

Las copias externas de contingencia podrán ubicarse
en Chile, siempre que se aprueben previamente
las condiciones técnicas, económicas, contractuales
y de protección de datos personales.

Si no se cumplen estas condiciones, se utilizará
una ubicación secundaria dentro de Ecuador.

Esta decisión complementa los ADR anteriores.
Cualquier cambio respecto a las regiones cloud
previamente seleccionadas deberá evaluarse
y documentarse antes del despliegue productivo.

La ubicación internacional constituye una propuesta
de arquitectura y no una implementación validada.

## Inventario de residencia de datos

| Dato | Bucket | Clave KMS | Datos personales | Retención propuesta | Ubicación objetivo |
|---|---|---|---|---|---|
| Guías y facturas | documentos | clave-documentos-2 | Sí | 7 años para comprobantes electrónicos; demás documentos según obligación aplicable | Ecuador |
| Documentos históricos | documentos | clave-documentos-1 | Sí | Según naturaleza documental | Ecuador |
| Fotografías y firmas de entrega | evidencias | clave-evidencias-1 | Sí | 1 año propuesto, sujeto a validación legal y operativa | Ecuador |
| Respaldos PostgreSQL | pg-backups | clave-pgbackups-1 | Potencialmente sí | 2 full y retención diff de 7, más WAL según configuración | Ecuador y copia externa autorizada |
| Objetos de prueba | pruebas-ha | No verificada | No previstos | Hasta finalizar las pruebas | Laboratorio |

Los plazos propuestos para documentos y evidencias
deberán validarse antes de su aplicación productiva.

La conservación de siete años corresponde a
comprobantes electrónicos según normativa tributaria.

El plazo de un año para fotografías y firmas
constituye una propuesta de diseño, no una obligación
legal identificada ni una política automatizada.

## Custodia de claves criptográficas

Las claves utilizadas para cifrar los objetos
se administrarán mediante Vault y KES.

LogiAndes mantendrá el control de:

- Administración de claves.
- Políticas de acceso.
- Fragmentos de desellado.
- Respaldos protegidos de Vault.
- Procedimientos de recuperación.
- Rotación de claves.
- Revocación y eliminación autorizada.

Las claves históricas deben mantenerse disponibles
mientras existan objetos que dependan de ellas.

Claves identificadas en el laboratorio:

- clave-documentos-1: clave histórica.
- clave-documentos-2: clave activa de documentos.
- clave-evidencias-1: evidencias de entrega.
- clave-pgbackups-1: respaldos PostgreSQL.
- clave-minio-interna-1: dominio interno previsto.

La rotación del bucket documentos se realizó
mediante la activación de una nueva clave KMS,
conservando la clave anterior.

No se presupone el recifrado automático
de todos los objetos históricos.

La recuperación fuera del sitio deberá contemplar
también los secretos y claves necesarios para
descifrar los respaldos.

## Transferencias internacionales y LOPDP

Antes de almacenar información personal fuera
del Ecuador se deberá:

1. Identificar categorías de datos y titulares.
2. Determinar las finalidades del tratamiento.
3. Evaluar el mecanismo legal de transferencia.
4. Verificar las condiciones del proveedor.
5. Formalizar los acuerdos contractuales aplicables.
6. Evaluar riesgos de seguridad y privacidad.
7. Documentar la ubicación de los datos.
8. Mantener control sobre las claves criptográficas.
9. Verificar la normativa de la jurisdicción destino.
10. Autorizar formalmente el despliegue.

Se considerarán los principios de finalidad,
minimización, proporcionalidad, conservación,
seguridad y responsabilidad proactiva.

La transferencia internacional se evaluará conforme
a los artículos 55 y siguientes de la LOPDP
y la normativa aplicable.

El cifrado no elimina por sí solo las obligaciones
legales relacionadas con los datos personales.

## Latencia y costos

La ubicación primaria en Ecuador busca reducir
la dependencia de conexiones internacionales
para el procesamiento operativo.

La ubicación secundaria deberá evaluarse mediante:

- Latencia de red.
- Rendimiento de transferencia.
- Tiempo de recuperación.
- Costos de almacenamiento.
- Costos de salida de datos.
- Costos de gestión de claves.
- Costos de infraestructura y operación.

Estas variables no fueron medidas en un despliegue
geográfico real durante la Tarea 4.

## Recuperación fuera del sitio

La arquitectura objetivo contempla una copia
externa de contingencia siguiendo el principio
de separación de dominios de fallo.

Se deberá evaluar una estrategia 3-2-1,
incluyendo copias independientes y recuperación
periódicamente verificada.

El laboratorio actual dispone de dos repositorios
con separación lógica sobre un mismo anfitrión.

Por tanto, no se considera validada una estrategia
de recuperación ante pérdida completa del sitio.

## Referencias regulatorias

- Ecuador. Ley Orgánica de Protección de Datos
  Personales. Registro Oficial 459, 26 de mayo de 2021.
- Reglamento General a la LOPDP.
- Servicio de Rentas Internas.
  Resolución NAC-DGERCGC18-00000233, artículo 11.
- Reglamento de Comprobantes de Venta,
  Retención y Documentos Complementarios,
  artículo 41.

## Evidencias de residencia y gestión de claves

- E46: Claves KMS definitivas.
- E56: Configuración SSE-KMS.
- E60: Claves posteriores a la rotación.
- E62: Nueva clave del bucket documentos.
- E64: Prueba de rotación de claves.
- E65: Respaldo de Vault posterior a la rotación.

