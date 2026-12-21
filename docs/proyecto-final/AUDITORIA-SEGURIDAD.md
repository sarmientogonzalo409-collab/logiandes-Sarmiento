# Auditoria de seguridad del repositorio

## Herramienta utilizada

Gitleaks version 8.30.1.

## Resultados iniciales

| Indicador | Resultado |
|---|---:|
| Commits analizados | 18 |
| Archivos analizados | 948 |
| Hallazgos historicos | 25 |
| Hallazgos actuales | 26 |

## Clasificacion preliminar

| Categoria | Cantidad |
|---|---:|
| Identificadores JWT | 7 |
| Routing keys RabbitMQ | 8 |
| Coincidencias UUID | 11 |
| Total | 26 |

Todos los hallazgos corresponden a la regla
generic-api-key.

## Controles implementados

- Exclusion de claves privadas.
- Exclusion de tokens JWT.
- Exclusion de archivos de entorno.
- Exclusion de credenciales RabbitMQ.
- Exclusion de secretos Keycloak.
- Exclusion de material de recuperacion Vault.
- Almacenamiento privado de reportes Gitleaks.
- Redaccion de valores sensibles en los reportes.

## Validaciones

El archivo de definiciones RabbitMQ contiene:

- 0 usuarios.
- 0 permisos.
- 30 colas.
- 5 exchanges.
- 43 bindings.
- 24 politicas.

Los ocho hallazgos de este archivo corresponden
por contexto a campos routing_key.

## Estado de revision

No se han confirmado credenciales reales entre
los hallazgos examinados.

La clasificacion exacta automatizada permanece
pendiente de validacion manual.

No se han deshabilitado reglas de deteccion
ni modificado el historial Git.

La publicacion definitiva queda condicionada
al cierre de esta revision.

## Evidencias

E998 - E1014.

## Resultados finales de auditoria

Fecha: 2026-12-20.
Herramienta: Gitleaks 8.30.1.

| Clasificacion | Historial | Archivos actuales |
|---|---:|---:|
| KID publico JWT | 6 | 10 |
| Routing keys RabbitMQ | 8 | 8 |
| Identificadores JWT Subject | 11 | 11 |
| Hallazgos excluidos de Git | 0 | 43 |
| Total | 25 | 72 |

Los once UUID pendientes corresponden al campo sub
registrado en eventos AUTHZ_ALLOWED.

Estos identificadores no constituyen credenciales
de autenticacion.

Los 29 hallazgos publicables y los 25 hallazgos
historicos fueron clasificados como falsos positivos
respecto a la deteccion de secretos.

Las claves privadas y tokens JWT detectados en
archivos locales se encuentran excluidos de Git.

No se modificaron las reglas de Gitleaks.
No se altero el historial Git.
No se eliminaron credenciales operativas.

## Evidencias finales

- E1146: auditoria Gitleaks.
- E1147: clasificacion de archivos publicables.
- E1148: verificacion de KID y routing keys.
- E1149: validacion de formato UUID.
- E1150: contraste con PostgreSQL.
- E1151: identificacion del campo JWT Subject.

## Riesgos residuales

- Revisar visualmente las evidencias graficas.
- Verificar valores de archivos de ejemplo.
- Minimizar identificadores personales en logs.
- Mantener la rotacion de credenciales.
- Proteger los reportes privados de Gitleaks.
- Ejecutar un control previo a la publicacion.

La ausencia de secretos confirmados en los hallazgos
analizados no garantiza ausencia absoluta de secretos.
