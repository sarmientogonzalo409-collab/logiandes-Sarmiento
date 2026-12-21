# LogiAndes - Proyecto Final

## Información académica

| Campo | Descripción |
|---|---|
| Proyecto | LogiAndes |
| Estudiante | Gonzalo Sarmiento |
| Actividad | Proyecto Final Integrador |
| Entorno | WSL, Docker y Kubernetes Kind |
| Fecha | 20 de diciembre de 2026 |
| Estado técnico | Implementado y validado |

## 1. Descripción

LogiAndes es una solución académica de arquitectura
distribuida orientada a procesos comerciales y logísticos,
con énfasis en disponibilidad, seguridad, escalabilidad,
resiliencia y continuidad operativa.

El proyecto final integra los componentes desarrollados
durante las siete actividades académicas anteriores.

## 2. Arquitectura implementada

- Kubernetes Kind con tres nodos.
- PostgreSQL con Patroni y HAProxy.
- RabbitMQ con tres nodos y treinta colas Quorum.
- Microservicios con patrón SAGA.
- Transactional Outbox e Inbox.
- Istio con mTLS y políticas de autorización.
- Keycloak con OAuth2, OIDC, JWT y PKCE.
- Gateway HTTPS con ModSecurity y OWASP CRS.
- Autoescalado mediante HPA y KEDA.
- Prometheus y Grafana.
- MinIO distribuido con cuatro nodos.
- Gestión de claves mediante KES y Vault.
- Respaldos pgBackRest en dos repositorios S3.

## 3. Diagrama de arquitectura

![Arquitectura integral LogiAndes](diagramas/arquitectura-proyecto-final.png)

Formatos disponibles:

- [Codigo fuente Mermaid](diagramas/arquitectura-proyecto-final.mmd)
- [Diagrama vectorial SVG](diagramas/arquitectura-proyecto-final.svg)
- [Imagen PNG](diagramas/arquitectura-proyecto-final.png)

## 4. Resultados principales

| Indicador | Resultado observado |
|---|---:|
| Nodos Kubernetes disponibles | 3/3 |
| Nodos PostgreSQL disponibles | 3/3 |
| Nodos RabbitMQ disponibles | 3/3 |
| Colas Quorum operativas | 30/30 |
| Nodos MinIO disponibles | 4/4 |
| Registros restaurados y validados | 788006 |
| Tablas verificadas mediante hash | 10 |
| Solicitudes exitosas en prueba HPA | 2700 |
| Pedidos confirmados en prueba de volumen | 300 |
| Paneles Grafana | 22 |
| Consultas PromQL validadas | 25 |
| Escenarios SAGA finales correctos | 4/4 |
| Eventos Outbox finales publicados | 28/28 |
| Eventos Outbox pendientes | 0 |
| Duplicados Inbox detectados | 0 |

## 5. Pruebas de resiliencia

| Componente | Resultado experimental |
|---|---|
| PostgreSQL | Elección de líder observada en 3 segundos |
| PostgreSQL API | Recuperación observable en 9 segundos |
| RabbitMQ | Elección de líderes en 4 segundos |
| Kubernetes | Capacidad mínima recuperada en 5 segundos |
| MinIO | Operación degradada validada durante 37 segundos |
| SAGA | Cuatro escenarios finales exitosos |

Los tiempos corresponden a mediciones experimentales
realizadas en el laboratorio y no constituyen garantías
de disponibilidad ni RTO productivos.

## 6. Documentación y evidencias

| Directorio | Contenido |
|---|---|
| adr/ | Decisiones arquitectónicas |
| diagramas/ | Diagramas de arquitectura |
| docs/proyecto-final/ | Documentación consolidada |
| evidencias/proyecto-final/ | Evidencias técnicas y gráficas |
| infra/ | Infraestructura como código |
| data/ | PostgreSQL y respaldos |
| messaging/ | RabbitMQ y mensajería |
| services/ | Microservicios |
| security/ | Seguridad y autenticación |
| scaling/ | Escalabilidad y observabilidad |
| storage/ | Almacenamiento y cifrado |
| informe/ | Informes académicos |

## 7. Seguridad

Las credenciales operativas, claves privadas, tokens,
archivos de entorno y material de recuperación de Vault
se conservan fuera del control de versiones.

La auditoría Gitleaks forma parte del procedimiento
de revisión previo a la publicación del proyecto.

## 8. Alcance y limitaciones

El entorno final integrado se ejecuta sobre WSL,
Docker y Kubernetes Kind en un único equipo anfitrión.

Las pruebas demuestran resiliencia ante fallos
controlados de componentes, pero no representan
tolerancia ante la pérdida del anfitrión completo.

La infraestructura Azure corresponde a las actividades
previas de diseño e infraestructura como código.

---

# Documentación histórica de las tareas anteriores

# LogiAndes: propuesta de arquitectura de solución

## Información académica

| Campo | Descripción |
|---|---|
| Proyecto | LogiAndes |
| Estudiante | Gonzalo Sarmiento |
| Actividad | Tarea 1 – Diseño de arquitectura inicial y evaluación Well-Architected |
| Tipo de documento | Propuesta académica de arquitectura |

## 1. Descripción del proyecto

LogiAndes es un caso de estudio orientado al diseño de una solución tecnológica para apoyar los procesos de una empresa comercial y logística. La propuesta define una arquitectura inicial en la nube, considerando la disponibilidad de los servicios, la protección de la información, la continuidad operativa, la capacidad de evolución y la mantenibilidad de la solución.

## 2. Objetivo del repositorio

Centralizar los artefactos técnicos y académicos que sustentan la propuesta de arquitectura: informe principal, diagramas de arquitectura basados en C4 y registros de decisiones arquitectónicas (ADR).

## 3. Estructura del repositorio

```text
LogiAndes_Tarea1/
├── adr/
│   ├── ADR-001-estilo-arquitectonico.md
│   ├── ADR-002-recuperacion-desastres.md
│   └── ADR-003-modelo-despliegue.md
├── diagramas/
│   ├── contexto.mmd
│   └── contenedores.mmd
├── informe/
│   └── Sarmiento_Gonzalo_Tarea1.pdf
├── README.md
├── GUIA_GITHUB.md
└── .gitignore
```

## 4. Artefactos de arquitectura

- **Informe académico:** presenta el alcance, las características arquitectónicas, los indicadores SLI/SLO, objetivos de recuperación, evaluación Well-Architected, conclusiones y próximos pasos.
- **Modelo C4 – Contexto:** representa el sistema LogiAndes, sus actores y las relaciones con sistemas externos.
- **Modelo C4 – Contenedores:** describe los principales bloques de software, sus responsabilidades y relaciones.
- **ADR-001 – Estilo arquitectónico:** documenta la selección del estilo arquitectónico y sus compensaciones.
- **ADR-002 – Recuperación ante desastres:** registra las decisiones relacionadas con continuidad y recuperación.
- **ADR-003 – Modelo de despliegue:** describe el enfoque de despliegue propuesto y sus consideraciones.

Los diagramas se encuentran en formato Mermaid (`.mmd`) y pueden visualizarse directamente en GitHub o mediante [Mermaid Live Editor](https://mermaid.live/).

## 5. Consideraciones y supuestos

Este repositorio contiene un diseño de referencia con fines académicos; no representa una infraestructura desplegada ni evidencia de pruebas operativas. Los valores de SLI/SLO, RTO/RPO y disponibilidad son objetivos de diseño que deberán validarse mediante pruebas, monitoreo y datos reales de operación.

La selección de regiones de nube indicada en el informe constituye un supuesto técnico de la propuesta. Antes de procesar información personal real, deberán evaluarse los requisitos legales, regulatorios y de privacidad aplicables en Ecuador, incluidas las condiciones para transferencias internacionales de datos.

## 6. Repositorio y entrega

**Repositorio Git:** [LogiAndes – Gonzalo Sarmiento](https://github.com/sarmientogonzalo409-collab/logiandes-Sarmiento)

El informe final está disponible en `informe/Sarmiento_Gonzalo_Tarea1.pdf`. Para la entrega académica, debe cargarse ese documento en el aula virtual con el nombre `Sarmiento_Gonzalo_Tarea1.pdf`, de acuerdo con las indicaciones de la actividad.

---

# Tarea 2 - Infraestructura como codigo

## Objetivo

Implementar y validar una infraestructura de nube
automatizada, segura y tolerante a fallos para LogiAndes.

## Tecnologias utilizadas

- Microsoft Azure for Students.
- OpenTofu 1.13.11.
- AzureRM 4.81.0.
- Ubuntu Server 24.04 LTS.
- HAProxy.
- Python 3.
- TFLint.
- Gitleaks.
- Azure CLI.

## Arquitectura implementada

La infraestructura se despliega en Chile Central
y contempla:

- Una red virtual 10.0.0.0/16.
- Una subred publica.
- Dos subredes privadas de aplicaciones.
- Una subred aislada de datos.
- Dos servidores de aplicacion en diferentes zonas.
- Un servidor bastion con HAProxy.
- Grupos de seguridad con denegacion por defecto.
- Acceso SSH mediante llaves.
- Backend remoto cifrado en Azure Blob Storage.

## Estructura del proyecto

| Directorio | Descripcion |
|---|---|
| adr/ | Decisiones de arquitectura |
| diagramas/ | Diagramas de la solucion |
| infra/envs/dev/ | Configuracion del entorno DEV |
| infra/modules/network/ | Modulo de red y seguridad |
| infra/modules/compute/ | Modulo de maquinas virtuales |
| scripts/ | Monitoreo de disponibilidad |
| informe/ | Informes academicos |

## Procedimiento de despliegue

1. Autenticarse en Azure mediante Azure CLI.
2. Preparar el almacenamiento remoto y sus permisos.
3. Configurar el backend correspondiente.
4. Crear terraform.tfvars desde el archivo de ejemplo.
5. Configurar la variable TF_VAR_state_passphrase.
6. Ejecutar tofu init.
7. Ejecutar tofu fmt -check -recursive.
8. Ejecutar tofu validate.
9. Ejecutar TFLint y Gitleaks.
10. Ejecutar tofu plan y revisar los cambios.
11. Ejecutar tofu apply con el plan aprobado.

## Resultados de la implementacion

| Indicador | Resultado |
|---|---:|
| Recursos desplegados | 40 |
| Maquinas virtuales | 3 |
| Zonas de disponibilidad de aplicaciones | 2 |
| Solicitudes HTTP | 240 |
| Solicitudes exitosas | 234 |
| Solicitudes fallidas | 6 |
| Disponibilidad experimental | 97,50% |
| Deteccion desde orden de apagado | 18,05 s |
| Recuperacion desde orden de encendido | 26,15 s |
| Versiones del estado observadas | 37 |

## Seguridad

- Cifrado del estado y planes mediante AES-GCM.
- Derivacion de clave mediante PBKDF2.
- Bloqueo remoto mediante Azure Blob Lease.
- Versionado del estado remoto.
- Autenticacion SSH mediante llave publica.
- Acceso root y contrasenas deshabilitados en la
  configuracion SSH de las aplicaciones.
- Segmentacion de red mediante NSG.

## Limitaciones

El bastion y HAProxy comparten una maquina virtual
debido a las restricciones de cuota de la suscripcion.

La tolerancia a fallos demostrada corresponde a la capa
de aplicaciones, no al balanceador de carga.

La disponibilidad obtenida corresponde exclusivamente
a la ventana experimental de monitoreo.

La subred de datos se encuentra reservada para una
futura implementacion de PostgreSQL.

## Decision de arquitectura

Consultar ADR-004 para conocer la justificacion de
la implementacion en Microsoft Azure.


## Configuracion del backend remoto

Desde infra/envs/dev:

    cp backend.hcl.example backend.hcl
    nano backend.hcl
    tofu init -backend-config=backend.hcl

Completar backend.hcl con los datos del almacenamiento
remoto previamente creado en Azure.

La contraseña de cifrado debe configurarse mediante
TF_VAR_state_passphrase y nunca publicarse en GitHub.

## Ejecucion del monitoreo

Desde la raiz del repositorio:

    export LOGIANDES_URL="http://IP_BALANCEADOR/healthz"
    python3 scripts/monitor_ha.py

El script realiza 240 solicitudes programadas a intervalos
de un segundo y genera un archivo CSV de resultados.


---

# Tarea 3 - Alta disponibilidad y recuperación de datos

## Objetivo

Implementar y validar una arquitectura de base de datos
transaccional con alta disponibilidad, replicación,
respaldos cifrados y recuperación a un punto en el tiempo.

## Tecnologías utilizadas

- PostgreSQL 16.15.
- Patroni 4.1.5.
- etcd 3.5.21.
- HAProxy 3.0.
- pgBackRest 2.50.
- MinIO.
- Docker Compose.
- WSL y Ubuntu.
- Python 3.
- TLS y SCRAM-SHA-256.

## Arquitectura implementada

- Un nodo PostgreSQL primario.
- Dos nodos PostgreSQL secundarios.
- Tres miembros etcd.
- HAProxy para lectura y escritura.
- Redes independientes de aplicaciones y datos.
- Repositorio de respaldos compatible con S3.
- Respaldos cifrados mediante AES-256-CBC.
- Archivado continuo de WAL.
- Instancia independiente para restauraciones PITR.

## Resultados experimentales

| Indicador | ASYNC | SYNC | QUORUM |
|---|---:|---:|---:|
| RTO (s) | 23.833 | 21.437 | 26.090 |
| Transacciones confirmadas | 427 | 438 | 415 |
| ACK perdidos | 0 | 0 | 0 |
| p95 baseline SQL (ms) | 33.076 | 31.244 | 29.944 |
| p95 failover SQL (ms) | 30.640 | 32.078 | 30.123 |

## Restauración PITR

| Indicador | Resultado |
|---|---:|
| Pedidos antes del borrado | 2781 |
| Pedidos después del borrado | 2681 |
| Pedidos restaurados | 2781 |
| Registros recuperados | 100 de 100 |
| Registros de prueba perdidos | 0 |
| Recuperación de referencias | 100% |
| Tiempo total del procedimiento | 145.604 s |

El tiempo total incluye pausas manuales entre comandos.

## Decisión arquitectónica

Se seleccionó replicación síncrona estricta por quórum
ANY 1, priorizando la durabilidad de los pedidos
confirmados.

Consultar:

[ADR-0004 - Modo de replicación](adr/0004-modo-de-replicacion.md)

## Seguridad

- Comunicación PostgreSQL mediante TLS.
- Autenticación SCRAM-SHA-256.
- Segmentación de redes.
- Credenciales mediante variables de entorno.
- Respaldos cifrados.
- Verificación TLS del repositorio S3.
- Recuperación PITR en volúmenes independientes.
- Sanitización de evidencias antes de su publicación.

## Limitaciones

- Laboratorio implementado mediante Docker sobre WSL.
- No se validó PostgreSQL en distintas zonas de Azure.
- Las latencias SQL no representan la latencia de API.
- Se realizó un experimento por modo de replicación.
- HAProxy y MinIO son puntos únicos de fallo.
- La recuperación PITR fue validada en solo lectura.
- El objetivo PITR fue seleccionado 71.451 segundos
  antes del borrado, superior a la referencia de 60 segundos.
- No se observaron pérdidas de los registros evaluados,
  sin que ello garantice ausencia de pérdidas futuras.

## Documentación técnica

- [Implementación de datos](data/README.md)
- [Decisión de replicación](adr/0004-modo-de-replicacion.md)
- [Evidencias experimentales](data/evidencias/)


---

# Tarea 4 - Almacenamiento distribuido y gestión de claves

## Objetivo

Implementar almacenamiento distribuido de objetos,
cifrado, gestión de claves, control de acceso y
recuperación de respaldos PostgreSQL.

## Tecnologías utilizadas

- MinIO distribuido.
- HAProxy.
- HashiCorp Vault 1.20.4.
- MinIO KES.
- pgBackRest 2.50.
- PostgreSQL 16.15.
- Patroni 4.1.5.
- Docker Compose y WSL.
- TLS, SSE-KMS y AES-256-CBC.
- Cron y SHA-256.

## Arquitectura implementada

- Cuatro nodos MinIO con Erasure Coding EC:2.
- HAProxy con balanceo Round Robin.
- Vault con almacenamiento persistente Raft.
- Sellado Shamir con umbral de 3 de 5.
- KES integrado con Vault mediante AppRole.
- Políticas IAM de mínimo privilegio.
- Dos repositorios de respaldo pgBackRest.
- Restauración PostgreSQL en instancia aislada.

## Resultados experimentales

| Indicador | Resultado |
|---|---|
| Nodos MinIO | 4 |
| Tolerancia a la pérdida de un nodo | Validada |
| Lectura y escritura durante el fallo | Exitosa |
| Pruebas IAM iniciales | 18/18 |
| Pruebas IAM posteriores al ajuste | 18/18 |
| Buckets validados con SSE-KMS | 3/3 |
| Objetos recuperados tras rotación | 2/2 |
| Registros originales PostgreSQL | 2681 |
| Registros restaurados PostgreSQL | 2681 |
| Diferencia de registros | 0 |
| Integridad SHA-256 | Coincidente |
| Respaldo diferencial repo1 | 3.263 s |
| Respaldo diferencial repo2 | 2.708 s |
| Código de salida del respaldo | 0 |
| Evidencias técnicas | 128 |

## Buckets

| Bucket | Cuota | Versionado | Clave KMS |
|---|---|---|---|
| pg-backups | 4.7 GiB | Sí | clave-pgbackups-1 |
| documentos | 1.9 GiB | Sí | clave-documentos-2 |
| evidencias | 1.9 GiB | No | clave-evidencias-1 |

La clave clave-documentos-1 se conserva para
permitir el acceso a objetos históricos.

## Política de respaldos

- Completo: domingo a las 02:00.
- Diferencial: lunes a sábado a las 02:00.
- Destinos: repo1 y repo2.
- Retention full: 2 por repositorio.
- Retention diff: 7 por repositorio.
- Archivado continuo de WAL.

## Residencia de datos

Se propone un modelo híbrido con datos operativos
en Ecuador y una copia externa de contingencia
sujeta a validación técnica y legal conforme a
la LOPDP.

## Diagrama de arquitectura

![Arquitectura Tarea 4](diagramas/arquitectura-storage-tarea4.svg)

## Documentación técnica

- [README técnico](storage/README.md)
- [Política de retención](storage/POLITICA_RETENCION.md)
- [ADR 0005](adr/0005-residencia-de-datos.md)
- [Diagrama Mermaid](diagramas/arquitectura-storage-tarea4.mmd)
- [Evidencias](storage/evidencias-tarea4/README.md)
- [Informe académico](informe/Sarmiento_Gonzalo_Tarea4.pdf)

## Limitaciones

- Laboratorio ejecutado mediante Docker sobre WSL.
- Los repositorios comparten el equipo anfitrión.
- No se validó una separación geográfica real.
- Vault requiere desellado después de reinicios.
- HAProxy constituye un punto único de acceso.
- No se evaluó la expiración en la última prueba.
- No se midieron nuevamente los objetivos RTO/RPO.
- La prueba de automatización se ejecutó manualmente
  mediante el mismo script utilizado por cron.

## Entrega académica

- Estudiante: Gonzalo Sarmiento.
- Fecha: 7 de diciembre de 2026.
- Rama: tarea-4.
- Tag de entrega: entregable-4.


---

# Tarea 5 - Mensajería distribuida y coordinación SAGA

## Objetivo

Implementar una arquitectura de mensajería
distribuida para coordinar el procesamiento de
pedidos, garantizar la consistencia eventual,
gestionar fallos y ejecutar acciones compensatorias.

## Tecnologías utilizadas

- RabbitMQ 4.2.9.
- Kubernetes Kind.
- RabbitMQ Cluster Operator.
- Cert-manager.
- PostgreSQL con Patroni y HAProxy.
- Python y FastAPI.
- Pika y Psycopg.
- JSON Schema Draft 2020-12.
- TLS.
- Transactional Outbox.
- Inbox e idempotencia.
- Patrón SAGA mediante orquestación.

## Arquitectura implementada

- Tres brokers RabbitMQ.
- Cinco exchanges de aplicación.
- Treinta quorum queues.
- Usuarios independientes por servicio.
- Comunicación AMQP mediante TLS.
- Ocho componentes de aplicación.
- Trece instancias de consumidores.
- Publisher Confirms.
- ACK manual posterior al commit.
- Reintentos de 5, 30 y 120 segundos.
- Dead Letter Queue por dominio.
- Persistencia de estados y compensaciones SAGA.
- Trece contratos JSON versionados.

## Resultados experimentales

| Indicador | Resultado |
|---|---:|
| Brokers RabbitMQ | 3 |
| Quorum queues | 30 |
| Contratos JSON | 13 |
| Pedidos de prueba piloto | 100 |
| Pedidos de carga definitiva | 15000 |
| Solicitudes HTTP exitosas | 15000 |
| Tasa efectiva de aceptación HTTP | 49.99 pedidos/s |
| Duración de generación de carga | 300.08 s |
| Latencia media HTTP | 81.22 ms |
| Latencia p95 HTTP | 230.22 ms |
| Pedidos confirmados | 12750 |
| Pedidos cancelados | 2250 |
| Pedidos pendientes | 0 |
| Eventos y comandos Outbox | 93000 |
| Outbox pendientes | 0 |
| Entregas esperadas | 135750 |
| Entregas procesadas | 135750 |
| Entregas faltantes | 0 |
| Entregas inesperadas | 0 |
| Efectos duplicados detectados | 0 |
| Facturas generadas | 12750 |
| Notificaciones registradas | 15000 |
| Registros de rastreo | 30000 |
| Compensaciones ejecutadas | 2250 |
| Liberaciones de crédito | 1500 |
| Liberaciones de vehículos | 750 |
| Mensajes JSON validados | 93648 |
| Mensajes JSON inválidos | 0 |
| Errores de conciliación | 0 |
| Registros conservados de Tarea 3 | 2681 |

## Coordinación SAGA

Se seleccionó una arquitectura de orquestación
asíncrona con consistencia eventual.

El orquestador coordina:

1. Creación del pedido.
2. Reserva de crédito.
3. Asignación de vehículo.
4. Confirmación del pedido.
5. Rastreo, facturación y notificaciones.

En escenarios de fallo se ejecutan compensaciones
para liberar recursos previamente asignados.

## Pruebas de resiliencia

Durante la carga definitiva se realizaron:

- Interrupción del consumidor de facturación
  durante aproximadamente 65 segundos.
- Eliminación y recreación de un broker RabbitMQ.
- Escalamiento horizontal de consumidores.
- Conciliación de pedidos, Outbox e Inbox.

La conciliación definitiva no detectó pérdidas
de entregas ni efectos duplicados en el conjunto
evaluado.

## Escalamiento horizontal

| Consumidor | Instancias finales |
|---|---:|
| Orquestador | 4 |
| Despacho | 3 |
| Crédito | 2 |
| Rastreo | 2 |
| Facturación | 1 |
| Notificaciones | 1 |
| Total | 13 |

## Gestión de errores

Se validaron reintentos mediante colas con TTL
de 5, 30 y 120 segundos.

Un mensaje defectuoso generado intencionalmente
permaneció en rastreo.dlq como evidencia de prueba.

Las demás colas principales, de reintento
y DLQ finalizaron sin mensajes pendientes.

## Documentación técnica

- [ADR 0006](adr/0006-coordinacion-saga.md)
- [Catálogo de eventos](messaging/CATALOGO_EVENTOS.md)
- [Contratos JSON](services/schemas/v1/)
- [Topología RabbitMQ](messaging/definitions/definitions.json)
- [Arquitectura de mensajería](diagramas/arquitectura-mensajeria-tarea5.mmd)
- [Diagrama C4](diagramas/contenedores-tarea5.mmd)
- [Secuencia SAGA](diagramas/secuencia-saga-tarea5.mmd)
- [Evaluación Well-Architected](informe/WELL_ARCHITECTED_TAREA5.md)
- [Evidencias experimentales](evidencias/tarea5/)
- [Conciliación definitiva](evidencias/tarea5/E529-conciliacion-definitiva.txt)
- [Validación JSON](evidencias/tarea5/E531-validacion-final-contratos.txt)

## Limitaciones

- Laboratorio ejecutado sobre WSL y Kubernetes Kind.
- Los brokers comparten un nodo Kubernetes.
- No existe separación física de dominios de fallo.
- Los servicios utilizan una base de datos compartida.
- Las operaciones empresariales son simuladas.
- La tasa de aceptación HTTP no equivale a la
  tasa de finalización de la SAGA.
- Se observó acumulación de mensajes durante
  la prueba de carga.
- Se recomienda reutilizar conexiones PostgreSQL.
- No se midió nuevamente el RTO y RPO global.
- No se determinó el tiempo exacto de recuperación
  del broker.
- Los contratos específicos se validan mediante
  una prueba independiente.
- Se recomienda implementar monitoreo automatizado.

## Entrega académica

- Estudiante: Gonzalo Sarmiento.
- Fecha: 13 de diciembre de 2026.
- Rama: tarea-5.
- Tag previsto de entrega: entregable-5.


## Diagramas de arquitectura - Tarea 5

### Arquitectura de mensajería

![Arquitectura RabbitMQ](diagramas/arquitectura-mensajeria-tarea5.svg)

### C4 - Diagrama de contenedores

![Contenedores LogiAndes](diagramas/contenedores-tarea5.svg)

### Secuencia de coordinación SAGA

![Secuencia SAGA](diagramas/secuencia-saga-tarea5.svg)



# Tarea 6 - Seguridad de microservicios y Zero Trust

## Objetivo

Implementar controles de defensa en profundidad
sobre la arquitectura distribuida de LogiAndes,
incorporando autenticacion, autorizacion,
proteccion perimetral y seguridad de las
comunicaciones entre microservicios.

## Tecnologias utilizadas

| Tecnologia | Version o configuracion |
|---|---|
| Kubernetes Kind | Kubernetes 1.37.0 |
| Microservicios LogiAndes | 6.0.2 |
| Python | 3.14 |
| Istio | 1.32.0 |
| Keycloak | 26.8.2 |
| ModSecurity | 3.0.17 |
| OWASP CRS | 4.31.0, PL1 |
| PyJWT | 2.15.1 |
| Cryptography | 51.0.1 |
| Grafana k6 | 2.4.0 |
| PostgreSQL | 16 |
| RabbitMQ | Cluster de tres brokers |

## Arquitectura implementada

- Ocho microservicios desplegados en Kubernetes.
- ServiceAccounts independientes.
- Nginx Gateway con HTTPS.
- ModSecurity y OWASP CRS en modo bloqueo.
- Rate limiting de 50 solicitudes/s por IP.
- Istio con mTLS STRICT.
- Autorizacion por identidad de servicio.
- Keycloak con PostgreSQL persistente.
- Authorization Code con PKCE S256.
- Client Credentials para integraciones.
- Validacion JWT RS256 mediante JWKS.
- Autorizacion RBAC.
- RabbitMQ mediante AMQPS.
- PostgreSQL mediante TLS.
- Contenedores no root y limites de recursos.

## Arquitectura de seguridad

[Diagrama de arquitectura](diagramas/arquitectura-seguridad-tarea6.mmd)

## Matriz de autorizacion

| Operacion | Cliente corporativo | Despachador | Auditor |
|---|---|---|---|
| Consultar health | Si | Si | Si |
| Crear pedido | Si | No | No |
| Consultar pedido | Si | Si | Si |
| Consultar factura | Si | No | Si |

El endpoint health no requiere JWT.

La matriz controla operaciones por rol.
La autorizacion individual por propietario
del pedido permanece como riesgo residual.

## Resultados de seguridad

| Escenario | Resultado | Evidencia |
|---|---|---|
| SQL Injection | HTTP 403 | E655 |
| XSS | HTTP 403 | E655 |
| Rate Limiting | HTTP 429 | E658 |
| JWT ausente o invalido | HTTP 401 | E645 |
| JWT expirado | HTTP 401 | E648 |
| Auditor ejecutando escritura | HTTP 403 | E651 |
| Conexion sin mTLS | Rechazada | E633 |
| Servicio no autorizado | HTTP 403 | E632 |

Los siete escenarios obligatorios fueron
superados. La prueba JWT incluye variantes
de ausencia, invalidez y expiracion.

## Resultados de carga

- Tasa objetivo: 200 solicitudes/s.
- Duracion: 30 segundos.
- Solicitudes procesadas: 6001.
- HTTP 200: 1520.
- HTTP 429: 4481.
- Respuestas inesperadas: 0.
- Iteraciones descartadas: 0.
- Latencia p95 general: 283.11 ms.
- Latencia p95 aceptadas: 559.52 ms.

Evidencia definitiva: E658.

## Regresion SAGA

| Escenario | Estado final |
|---|---|
| Normal | CONFIRMADO |
| Sin credito | CANCELADO |
| Sin vehiculo | CANCELADO |
| Fallo de confirmacion | CANCELADO |

Las cuatro pruebas finalizaron correctamente
con autenticacion JWT habilitada.

Evidencias: E654 y E660.

## Documentacion tecnica

- [STRIDE inicial](security/stride/STRIDE-INICIAL.md)
- [STRIDE final](security/stride/STRIDE-FINAL.md)
- [ADR 007 - Malla](adr/0007-malla-de-servicios.md)
- [ADR 008 - JWT](adr/0008-validacion-jwt.md)
- [ADR 009 - WAF](adr/0009-nivel-paranoia-waf.md)
- [Analisis WAF](security/stride/ANALISIS-WAF.md)
- [Rate Limiting](security/stride/ANALISIS-RATE-LIMITING.md)
- [Analisis mTLS](security/stride/ANALISIS-MTLS.md)
- [Well-Architected](security/stride/WELL-ARCHITECTED-SEGURIDAD.md)
- [Indice de evidencias](security/INDICE-EVIDENCIAS.md)
- [Evidencias experimentales](evidencias/tarea6/)
- [Integridad SHA256](evidencias/tarea6/SHA256SUMS)
- [Guia de reproduccion](security/REPRODUCIBILIDAD.md)

## Limitaciones

- Kubernetes Kind de un unico nodo.
- Keycloak con una sola replica.
- Cuenta PostgreSQL compartida por microservicios.
- Autorizacion por objeto pendiente.
- Cifrado de Secrets en reposo no verificado.
- Ausencia de SIEM centralizado.
- Pruebas de carga desde una sola IP.
- RabbitMQ conserva TLS y autenticacion propios.
- Arquitectura evaluada con datos simulados.

La implementacion corresponde a un laboratorio
academico y no constituye una certificacion
de seguridad para produccion.

## Entrega academica

- Estudiante: Gonzalo Sarmiento.
- Fecha: 13 de diciembre de 2026.
- Rama: tarea-6.
- Tag previsto: entregable-6.


## Automatizacion y observabilidad del proyecto final

Version final: logiandes-services:8.0.0

Comandos principales:

- make help
- make validate
- make status
- make test

Documentacion complementaria:

- [Despliegue](docs/proyecto-final/DESPLIEGUE.md)
- [Resultados](docs/proyecto-final/RESULTADOS.md)
- [Limitaciones](docs/proyecto-final/LIMITACIONES.md)
- [Runbook SLO](observability/runbooks/SLO-ALERTAS.md)
- [Modelo FinOps](docs/finops/escenarios-costos.csv)

El Makefile requiere infraestructura previamente preparada.

---

# Entrega final - LogiAndes

## Informacion academica

- Estudiante: Gonzalo Sarmiento
- Proyecto: LogiAndes
- Entregable: Proyecto Final
- Rama: proyecto-final
- Etiqueta prevista: proyecto-final
- Fecha: 20 de diciembre de 2026

## Informe final

- [Informe final PDF](informe/Sarmiento_Gonzalo_ProyectoFinal.pdf)

## Documentacion consolidada

- [Arquitectura final](docs/proyecto-final/ARQUITECTURA.md)
- [Manual de despliegue](docs/proyecto-final/DESPLIEGUE.md)
- [Manual de operacion](docs/proyecto-final/MANUAL-OPERACION.md)
- [Resultados experimentales](docs/proyecto-final/RESULTADOS.md)
- [Indice de ADR](adr/INDICE.md)
- [Evaluacion Well-Architected](docs/proyecto-final/WELL-ARCHITECTED-FINAL.md)
- [Matriz de riesgos](docs/proyecto-final/MATRIZ-WELL-ARCHITECTED.csv)
- [Auditoria de seguridad](docs/proyecto-final/AUDITORIA-SEGURIDAD.md)
- [Indice de evidencias](docs/proyecto-final/INDICE-EVIDENCIAS.md)
- [Inventario de evidencias](docs/proyecto-final/INVENTARIO-EVIDENCIAS.md)
- [Limitaciones](docs/proyecto-final/LIMITACIONES.md)

## Diagramas C4

- [Contexto](diagramas/c4-contexto-final.svg)
- [Contenedores](diagramas/c4-contenedores-final.svg)
- [Despliegue](diagramas/c4-despliegue-final.svg)

## Resultados destacados

- Kubernetes KIND con tres nodos.
- PostgreSQL con Patroni y replicacion por quorum.
- RabbitMQ con tres brokers y treinta colas Quorum.
- MinIO distribuido con KES y Vault.
- Restauracion verificada de 788006 registros.
- Cuatro escenarios SAGA validados.
- Seguridad mediante JWT, Istio mTLS y WAF.
- Escalabilidad mediante HPA y KEDA.
- 300 pedidos confirmados y facturados.
- OpenTelemetry, Prometheus, Grafana, Loki y Tempo.
- Trece decisiones arquitectonicas.
- Veinticinco registros Well-Architected.

## Comandos de administracion

    make help
    make validate
    make status
    make test

Consultar el manual de despliegue para conocer
los requisitos y procedimientos de instalacion.

## Video demostrativo

Pendiente de grabacion y publicacion.

## Alcance y limitaciones

Los resultados corresponden a un laboratorio academico.

No se ha demostrado la recuperacion integral del sitio,
el tiempo de despliegue desde cero ni todos los escenarios
de resiliencia bajo carga transaccional sostenida.

Consultar la documentacion de limitaciones.
