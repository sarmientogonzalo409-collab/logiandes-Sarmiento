# Experimentos de resiliencia - LogiAndes

## Escenarios ejecutados

| Experimento | Resultado observado | Evidencia |
|---|---|---|
| Fallo primario PostgreSQL | Eleccion de lider en 3 s | E958 |
| Recuperacion HTTP | 9 s observados | E962 |
| Interrupcion RabbitMQ | Eleccion de lideres en 4 s | E973 |
| Interrupcion MinIO | Operacion degradada validada | E989 |
| Drenado parcial Kubernetes | 33 s | E1118 |
| Interrupcion de facturacion | Suspension de 52 s | E1124 |
| Recuperacion de facturacion | 9.593 s tras reactivacion | E1125 |

## Documentacion

- [Evidencias experimentales](../evidencias/proyecto-final/)
- [Resultados](../docs/proyecto-final/RESULTADOS.md)
- [Manual de operacion](../docs/proyecto-final/MANUAL-OPERACION.md)
- [Limitaciones](../docs/proyecto-final/LIMITACIONES.md)

## Alcance

Los experimentos fueron ejecutados de forma controlada
en un laboratorio academico.

No se ha demostrado la perdida completa del sitio
ni la resiliencia bajo carga sostenida en todos los casos.

Este directorio documenta los experimentos realizados;
no constituye una suite automatizada de Chaos Engineering.
