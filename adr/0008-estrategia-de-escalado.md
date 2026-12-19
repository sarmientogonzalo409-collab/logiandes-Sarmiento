# ADR 0008 - Estrategia de escalado de LogiAndes

## Estado

Aceptado.

## Fecha

19 de diciembre de 2026.

## Contexto

LogiAndes utiliza una arquitectura de microservicios
desplegada sobre Kubernetes, con comunicaciones
sincronas mediante APIs REST y procesamiento
asincrono mediante RabbitMQ.

La plataforma debe responder a variaciones de carga
sin comprometer la disponibilidad, el rendimiento
ni la integridad de las operaciones de negocio.

El entorno experimental utiliza un cluster Kubernetes
de un nodo, con 8 CPU y aproximadamente 7,6 GiB
de memoria disponible.

Se establecen los siguientes objetivos:

- Latencia p95 inferior a 400 ms.
- Tasa de errores inferior al 0,1 %.
- Procesamiento integro de los pedidos aceptados.
- Reduccion de recursos durante periodos de inactividad.
- Escalado automatico de los consumidores de eventos.
- Evitar oscilaciones innecesarias de replicas.

## Alternativas consideradas

### Alternativa 1: Escalado manual

Configurar un numero fijo de replicas y realizar
ajustes manuales ante incrementos de demanda.

Ventajas:

- Implementacion sencilla.
- Comportamiento predecible.

Desventajas:

- Requiere intervencion operativa.
- Desaprovecha recursos durante periodos de inactividad.
- No responde automaticamente ante picos de demanda.

### Alternativa 2: HPA basado exclusivamente en CPU

Utilizar Horizontal Pod Autoscaler para incrementar
o reducir replicas segun el consumo de CPU.

Ventajas:

- Integracion nativa con Kubernetes.
- Configuracion relativamente sencilla.

Desventajas:

- La CPU no representa necesariamente la demanda real.
- No considera directamente las solicitudes HTTP.
- No identifica adecuadamente la acumulacion de
  mensajes en los consumidores asincronos.

### Alternativa 3: HPA multimetricas y KEDA

Utilizar HPA con metricas de CPU y solicitudes HTTP
para el servicio de Pedidos, complementado con KEDA
para los consumidores de RabbitMQ.

Ventajas:

- Escalado segun la naturaleza de cada servicio.
- Integracion con metricas tecnicas y de demanda.
- Escalado a cero para consumidores seleccionados.
- Mayor aprovechamiento de recursos.
- Posibilidad de ajustar ventanas de estabilizacion.

Desventajas:

- Mayor complejidad operativa.
- Dependencia de Metrics Server, Prometheus Adapter
  y KEDA.
- Arranques en frio para servicios escalados a cero.
- Necesidad de monitorear y ajustar los umbrales.

## Decision

Se selecciona la alternativa 3, combinando HPA
multimetricas y KEDA.

### Escalado del servicio de Pedidos

Se utiliza HPA autoscaling/v2 con dos metricas:

- ContainerResource CPU del contenedor pedidos.
- Solicitudes HTTP por segundo por pod, obtenidas
  mediante Istio, Prometheus y Prometheus Adapter.

Configuracion definitiva:

| Parametro | Valor |
|---|---|
| Replicas minimas | 2 |
| Replicas maximas | 3 |
| CPU request | 200m |
| CPU limit | 500m |
| Memory request | 96Mi |
| Memory limit | 256Mi |
| Objetivo CPU | 60 % |
| Objetivo RPS por pod | 2 |
| Estabilizacion Scale Up | 0 segundos |
| Estabilizacion Scale Down | 120 segundos |

El escalado utiliza la recomendacion de replicas
mas alta obtenida de las metricas disponibles.

La metrica de CPU corresponde al contenedor de
aplicacion, evitando incorporar directamente el
consumo del proxy Istio.

Se mantienen dos replicas minimas para reducir
el impacto de los arranques en frio de la API.

### Escalado de consumidores mediante KEDA

Se utiliza la longitud de las colas RabbitMQ
como indicador de demanda asincrona.

| Servicio | Cola | Minimo | Maximo |
|---|---|---:|---:|
| Facturacion Worker | facturacion.q | 0 | 2 |
| Notificaciones | notificaciones.q | 0 | 2 |
| Rastreo | rastreo.q | 1 | 2 |

El objetivo de escalado es de 20 mensajes por
replica, considerando mensajes pendientes y
mensajes sin confirmacion.

Facturacion Worker y Notificaciones utilizan:

- Polling interval: 5 segundos.
- Cooldown period: 120 segundos.
- Activacion ante una longitud de cola superior a cero.

Rastreo conserva una replica minima para evitar
arranques en frio y favorecer la continuidad del
procesamiento de eventos de seguimiento.

La API de Facturacion se mantiene separada de su
consumidor asincrono, permitiendo escalar el worker
a cero sin afectar la disponibilidad de la API.

### Seguridad

La conexion de KEDA con RabbitMQ utiliza HTTPS
y validacion del certificado TLS.

Las credenciales se administran mediante un Secret
de Kubernetes y TriggerAuthentication.

Se utiliza una cuenta de monitoreo con permisos
restringidos, sin acceso de publicacion o consumo
de mensajes.

### Gestion de recursos y salud

Se definen requests y limits para los contenedores
de aplicacion y recursos de los componentes
de infraestructura seleccionados.

Se implementan sondas startup, readiness y
liveness en los microservicios.

Las sondas liveness no dependen directamente de
la disponibilidad de PostgreSQL o RabbitMQ.

Las replicas de los Deployments autoscalados son
administradas por HPA y KEDA.

## Validacion experimental

Se ejecutaron pruebas de carga a traves del
Gateway HTTPS, utilizando autenticacion JWT.

La linea base establecio una demanda de 2 RPS.

Se ejecutaron perfiles de rampa hasta 6 RPS,
picos de hasta 12 RPS y carga sostenida de
6 RPS durante 20 minutos.

Posteriormente se repitio el perfil sostenido
con los parametros de autoescalado optimizados.

### Resultados de rendimiento

| Prueba | Pedidos aceptados | p95 ms | Errores | Descartados |
|---|---:|---:|---:|---:|
| Linea base | 360 | 158,00 | 0 % | N/A |
| Smoke | 61 | 171,27 | 0 % | 0 |
| Rampa | 2700 | 227,59 | 0 % | 0 |
| Pico | 1189 | 256,73 | 0 % | 0 |
| Sostenida original | 7197 | 364,36 | 0 % | 4 |
| Sostenida optimizada | 7201 | 245,11 | 0 % | 0 |

### Ajustes realizados

| Parametro | Original | Optimizado |
|---|---:|---:|
| CPU request Pedidos | 100m | 200m |
| HPA Scale Down | 300 s | 120 s |
| Cooldown Facturacion | 60 s | 120 s |
| Cooldown Notificaciones | 60 s | 120 s |

Se mantuvieron los objetivos de escalado, los
limites de replicas y la configuracion de k6.

### Resultados comparativos

- Reduccion de latencia p95: 32,73 %.
- Reduccion de latencia promedio: 21,76 %.
- Reduccion de latencia p99: aproximadamente 35 %.
- Iteraciones descartadas: de cuatro a cero.
- Transiciones observadas de KEDA: de 22 a 12.
- Reduccion de transiciones KEDA: 45,45 %.
- Replicas de Pedidos en reposo: de tres a dos.

### Comportamiento de RabbitMQ

| Cola | Promedio original | Promedio optimizado |
|---|---:|---:|
| Facturacion | 1,38 | 1,15 |
| Notificaciones | 1,18 | 0,81 |
| Rastreo | 8,07 | 4,85 |

Los picos de mensajes durante la prueba optimizada
fueron 36, 51 y 64, respectivamente.

Aunque algunos picos aumentaron, la acumulacion
promedio disminuyo y las colas principales y de
reintentos finalizaron sin mensajes pendientes.

### Integridad de datos

La validacion en PostgreSQL confirmo:

- 18708 pedidos registrados.
- 18708 pedidos confirmados.
- 18708 pedidos facturados.
- Cero facturas duplicadas.
- Cero eventos Outbox pendientes asociados.

Se mantuvo un mensaje en rastreo.dlq que ya
estaba registrado en la linea base, sin incremento
neto de mensajes en las DLQ.

### Observabilidad

Se utilizaron:

- Metrics Server.
- Prometheus.
- Prometheus Adapter.
- Grafana.
- KEDA.
- Metricas de Istio.
- Metricas de RabbitMQ.
- k6.

Se exportaron 14851 muestras de Prometheus y
227 intervalos de metricas k6 con granularidad
temporal de 15 segundos.

## Consecuencias positivas

- Adaptacion automatica a variaciones de demanda.
- Menor acumulacion promedio de mensajes.
- Reduccion de transiciones innecesarias de replicas.
- Mejor aprovechamiento de recursos en reposo.
- Cumplimiento de los SLO en la prueba optimizada.
- Conservacion de la integridad de los pedidos.
- Separacion del escalado sincronico y asincronico.

## Consecuencias negativas y riesgos

- Dependencia de la disponibilidad de las metricas.
- Arranques en frio en consumidores escalados a cero.
- Posibles retrasos de escalado por ventanas temporales.
- Mayor complejidad de monitoreo y configuracion.
- Capacidad limitada por los recursos del nodo.

Se observo que la metrica RPS puede quedar
temporalmente indisponible despues de actualizar
los pods. La recuperacion fue validada mediante
trafico funcional y consultas al adaptador.

## Relacion con Well-Architected Framework

### Eficiencia del rendimiento

El escalado automatico permite adaptar los recursos
a la demanda observada y validar el cumplimiento
de objetivos mediante pruebas de carga.

### Fiabilidad

Se mantienen replicas minimas en servicios
sensibles a arranques en frio y se valida
la integridad de las operaciones asincronas.

### Optimizacion de costos

El escalado a cero de consumidores y la reduccion
de replicas de Pedidos en reposo permiten disminuir
la capacidad de computo ociosa.

No se cuantifica un ahorro monetario debido a que
las pruebas se ejecutaron en un laboratorio local.

### Seguridad

Se utilizan autenticacion JWT, Istio mTLS,
comunicaciones TLS y administracion de credenciales
mediante Secrets.

### Excelencia operativa

Las configuraciones y scripts se mantienen
versionados y los resultados experimentales
se conservan como evidencias reproducibles.

## Limitaciones

Los resultados corresponden a un cluster de un
solo nodo y no constituyen una certificacion
de capacidad para produccion.

Las metricas fueron observadas con intervalos
de 15 segundos, por lo que pueden existir cambios
intermedios no registrados.

La prueba comparativa modifico varios parametros
simultaneamente y se realizo una sola repeticion.
Por tanto, no es posible atribuir individualmente
las mejoras a cada ajuste.

La prueba sostenida original registro cuatro
iteraciones descartadas. En la repeticion
optimizada no se reprodujo este incumplimiento.

## Evidencias

- E708: validacion de linea base.
- E714: configuracion HPA.
- E715: configuracion KEDA.
- E716: monitoreo RabbitMQ.
- E717: resultados de pruebas k6.
- E718: monitoreo de recursos y replicas.
- E723: configuracion optimizada.
- E724: validacion funcional SAGA.
- E725: validacion HPA optimizado.
- E726: estado posterior a optimizacion.
- E727: capturas finales de Grafana.
- E728: integridad de datos y recuperacion.
- E729: exportacion Prometheus.
- E730: exportacion k6.
- E731: analisis estadistico del autoescalado.

## Conclusion

Se adopta HPA multimetricas combinado con KEDA
como estrategia de escalado de LogiAndes.

La configuracion optimizada demostro mejoras
observables de rendimiento y estabilidad,
manteniendo la integridad de los pedidos
aceptados y recuperando las replicas minimas
al finalizar la demanda.

## Anexo - Sondas de componentes de infraestructura

La auditoria E732 confirma que todos los contenedores
principales de los microservicios de negocio cuentan
con requests, limits y sondas startup, readiness y
liveness.

RabbitMQ utiliza las sondas startup y readiness
gestionadas por RabbitMQ Cluster Operator.

No se incorpora una sonda liveness adicional al
broker para evitar introducir reinicios innecesarios
ante condiciones transitorias del cluster.

Los sidecars de Istio cuentan con recursos asignados
y sondas startup y readiness gestionadas mediante
la configuracion de inyeccion de Istio.

Estas excepciones corresponden a componentes de
infraestructura gestionados por operadores y no
a los contenedores de aplicacion desarrollados.

Evidencias:

- E732: auditoria de recursos y sondas.
- E732-02: auditoria RabbitMQ.
- E732-03: auditoria Istio.

### Validacion final de Gateway

Se incorporo una sonda startup al contenedor NGINX
mediante el parche versionado:

scaling/gateway-startup-probe-patch.yaml

La modificacion se realizo despues de las pruebas
de rendimiento.

Se valido el despliegue correcto, la disponibilidad
del servicio y la conexion HTTPS con resultado
HTTP 200 y validacion TLS satisfactoria.

Evidencia: E733-validacion-final-gateway.txt.
