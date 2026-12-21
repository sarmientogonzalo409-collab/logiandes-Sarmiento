# ADR-0012: Arquitectura final integrada

## Estado

Aceptado y validado parcialmente en laboratorio.

Fecha: 2026-12-20.
Responsable: Gonzalo Sarmiento.

## Contexto

La arquitectura inicial de LogiAndes contemplaba
un monolito modular con workers independientes.

Durante las tareas posteriores se evoluciono hacia
microservicios, mensajeria asincrona y Kubernetes.

## Alternativas

1. Mantener el monolito modular inicial.
2. Adoptar microservicios con comunicacion sincrona.
3. Adoptar microservicios orientados a eventos.

## Decision

Adoptar microservicios orientados a eventos,
con SAGA mediante orquestacion, Outbox e Inbox.

La arquitectura implementada comprende:

- Kubernetes KIND con tres nodos.
- Nueve deployments de microservicios Python.
- Imagen logiandes-services:8.0.0.
- RabbitMQ con tres brokers y treinta colas Quorum.
- PostgreSQL con tres nodos Patroni.
- Replicacion sincrona por quorum.
- HAProxy para acceso PostgreSQL.
- MinIO distribuido, KES y Vault.
- pgBackRest con dos repositorios.
- Istio, Keycloak, JWT y WAF.
- HPA y KEDA.
- Observabilidad integral.

## Justificacion

Separar responsabilidades de negocio y permitir
escalabilidad independiente de los consumidores.

Mantener consistencia eventual, recuperacion mediante
compensaciones y procesamiento idempotente.

## Consecuencias positivas

- Desacoplamiento de servicios.
- Escalabilidad independiente.
- Recuperacion de consumidores.
- Trazabilidad distribuida.
- Automatizacion mediante manifiestos y scripts.

## Consecuencias negativas

- Mayor complejidad operativa.
- Dependencia del orquestador.
- Base de datos compartida.
- Mayor consumo de recursos.
- Dependencias adicionales de infraestructura.

## Resultados finales

- PostgreSQL: nuevo lider en 3 segundos.
- Recuperacion HTTP observada en aproximadamente 9 s.
- Drenado parcial Kubernetes en 33 segundos.
- Recuperacion de facturacion en 9,593 segundos
  desde la reactivacion de KEDA.
- HPA Pedidos: escalado entre 2 y 3 replicas.
- Prueba de 300 pedidos confirmados y facturados.

## Riesgos residuales

- Los tres nodos KIND comparten un mismo anfitrion.
- El plano de control no es redundante.
- No existe separacion geografica demostrada.
- No se demostro recuperacion completa del sitio.
- No se valido RPO bajo carga continua en todos
  los escenarios de fallo.
- La distribucion de pods no garantiza aislamiento
  permanente entre nodos.

## Arquitectura objetivo

Conservar Azure y OpenTofu como referencia de
infraestructura cloud, considerando la residencia
hibrida definida en el ADR de almacenamiento.

La ubicacion productiva definitiva requiere
validacion tecnica, economica y legal.

## Relacion con decisiones anteriores

Sustituye el estilo arquitectonico inicial ADR-0001.

Actualiza el contexto experimental de los ADR
de SAGA, Istio y escalabilidad.

Los resultados historicos se conservan sin cambios.

## Evidencias

- E834-E844: arquitectura integrada y SAGA.
- E860-E884: escalabilidad.
- E954-E971: recuperacion PostgreSQL.
- E1114-E1120: resiliencia Kubernetes.
- E1124-E1126: recuperacion facturacion.
- E1133-E1137: consolidacion del repositorio.
- E1139-E1140: arquitectura C4.
