# Validacion de Rate Limiting

## Configuracion

- Herramienta: Grafana k6 v2.4.0.
- Tasa configurada: 200 solicitudes/s.
- Duracion: 30 segundos.
- Limite Nginx: 50 solicitudes/s por IP.
- Burst: 20.
- Codigo de rechazo: HTTP 429.
- HTTPS con validacion de certificado.

## Resultados

- Solicitudes totales: 6001.
- HTTP 200: 1519 (25.31%).
- HTTP 429: 4482 (74.69%).
- Errores inesperados: 0.
- Iteraciones perdidas: 0.
- Latencia p95 general: 635.47 ms.
- Latencia p95 aceptadas: 800.18 ms.
- Reinicios de pods: 0.
- Disponibilidad posterior: HTTP 200.

## Conclusion

El Gateway limita correctamente el exceso de
solicitudes y mantiene disponible el servicio.

## Limitaciones

Prueba realizada desde una unica IP de laboratorio
mediante port-forward y sobre el endpoint health.
No representa una prueba distribuida ni garantiza
el rendimiento de todos los endpoints.

## Evidencias

- E621: Resultados Grafana k6.
- E622: Estabilidad y auditoria Nginx.

## Regresion y validacion definitiva

| Indicador | E621 | E656 | E658 |
|---|---:|---:|---:|
| Solicitudes procesadas | 6001 | 5977 | 6001 |
| HTTP 200 | 1519 | 1518 | 1520 |
| HTTP 429 | 4482 | 4459 | 4481 |
| HTTP inesperados | 0 | 0 | 0 |
| Iteraciones descartadas | 0 | 24 | 0 |
| p95 general ms | 635.47 | 1110 | 283.11 |
| p95 aceptadas ms | 800.18 | 1300 | 559.52 |

La prueba E656 incumplio el umbral de cero
iteraciones descartadas.

Se incremento la preasignacion de usuarios
virtuales de 50 a 120 y el maximo de 100 a 200.

Se conservaron 200 solicitudes por segundo,
30 segundos de duracion y los umbrales originales.

La prueba E658 finalizo con codigo de salida 0.

Las diferencias de latencia entre ejecuciones
no permiten establecer causalidad exclusiva
respecto a los controles de seguridad.

El escenario utiliza una unica IP y el endpoint
health, por lo que no representa la totalidad
del trafico productivo.
