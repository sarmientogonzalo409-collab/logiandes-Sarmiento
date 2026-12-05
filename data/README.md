# LogiAndes - Entregable 3

## Ruta de despliegue

Ruta A: PostgreSQL 16 + Patroni + etcd.

## Componentes

- PostgreSQL 16
- Patroni
- etcd de tres miembros
- HAProxy
- pgBackRest
- MinIO provisional
- TLS y SCRAM-SHA-256

## Objetivos

- RTO ante caida del primario: <= 30 minutos.
- RPO ante caida del primario: <= 1 minuto.
- Latencia p95 de API: < 400 ms.
- Validacion de replicacion asincrona y sincrona.
- Recuperacion a un punto en el tiempo (PITR).

## Estado

Preparacion y validacion del entorno.
Despliegue y mediciones pendientes.
