# ADR-004: Implementación de infraestructura en Microsoft Azure

## Estado

Aceptado.

## Fecha

2026-12-01

## Contexto

En la Tarea 1 se planteó una arquitectura de referencia
sobre AWS para el caso LogiAndes.

Para la implementación práctica de la Tarea 2 se dispone
de una suscripción Azure for Students, que permite
utilizar recursos de infraestructura mediante créditos
educativos sin registrar una tarjeta de crédito.

## Decisión

Implementar la infraestructura como código utilizando
OpenTofu y Microsoft Azure en la región Chile Central.

Se mantienen los principios de segmentación de red,
seguridad, disponibilidad y automatización establecidos
en la arquitectura original.

## Implementación

- OpenTofu como herramienta de infraestructura como código.
- Azure Virtual Network con cuatro subredes.
- Network Security Groups con denegación por defecto.
- Dos servidores de aplicación en distintas zonas.
- Un servidor bastión con HAProxy.
- Autenticación SSH mediante llaves.
- Azure Blob Storage como backend remoto.
- Cifrado AES-GCM con derivación de clave PBKDF2.
- Bloqueo remoto y versionado del estado.
- Identidades administradas SystemAssigned.

## Resultados

- 40 recursos desplegados.
- 240 solicitudes HTTP durante la prueba de fallos.
- 234 solicitudes exitosas.
- 6 solicitudes fallidas.
- Disponibilidad experimental: 97,50%.
- Detección desde la orden de apagado: 18,05 segundos.
- Recuperación desde la orden de encendido: 26,15 segundos.

## Consecuencias positivas

- Aprovechamiento de los créditos educativos.
- Automatización reproducible de infraestructura.
- Separación de servidores de aplicación por zonas.
- Protección del estado mediante cifrado y bloqueo.
- Recuperación automática del balanceo de carga.

## Limitaciones

- Restricciones regionales y cuotas de Azure for Students.
- Bastión y HAProxy comparten una máquina virtual,
  constituyendo un punto único de fallo.
- Certificado HTTPS autofirmado para fines académicos.
- La subred de datos no incluye un servidor PostgreSQL.
- Durante la transición del fallo se perdieron seis
  solicitudes HTTP.
- Fue necesario utilizar Azure Cloud Shell debido a
  errores intermitentes de comunicación desde WSL.

## Relación con decisiones anteriores

Este ADR actualiza la elección del proveedor de nube
para la implementación práctica del ADR-003, conservando
las decisiones anteriores como registro histórico.
