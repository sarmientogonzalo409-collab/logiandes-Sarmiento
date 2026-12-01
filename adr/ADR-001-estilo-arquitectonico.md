# ADR-001: Estilo arquitectónico de LogiAndes

- **Estado:** Aceptado como línea base académica
- **Fecha:** 2026-11-30
- **Responsable:** Gonzalo Sarmiento

## Contexto
LogiAndes procesa aproximadamente 18.000 pedidos diarios, con picos de hasta 3×, recibe eventos GPS de 320 conductores y genera comprobantes electrónicos que deben enviarse al SRI. La solución monolítica actual reside en un servidor físico y presenta puntos únicos de falla y limitaciones de escalabilidad.

## Decisión
Adoptar un **monolito modular desplegado en contenedores**, stateless y escalable horizontalmente, acompañado de workers independientes para la integración asíncrona de facturación. Separar lógicamente los dominios de pedidos, rastreo y facturación, con persistencia y políticas de escalado apropiadas.

## Alternativas consideradas
1. **Microservicios independientes:** ofrecen aislamiento y escalado por dominio, pero elevan la complejidad operativa, observabilidad, despliegue, redes y costos para el alcance inicial.
2. **Monolito en una máquina virtual:** facilita migración y operación inicial, pero conserva puntos únicos de falla y limita el escalado principalmente vertical.
3. **Monolito modular en contenedores (seleccionada):** mantiene una complejidad moderada y permite redundancia multi-AZ y escalado horizontal; exige disciplina en límites modulares y pruebas.

## Consecuencias
- Se despliega más de una instancia de aplicación detrás de una entrada redundante.
- Los workers de facturación escalan por profundidad de cola.
- Los módulos deben mantener contratos claros para facilitar una futura extracción de servicios.
- El diseño no elimina el writer lógico único de cada base de datos; se mitiga con failover administrado y recuperación probada.

## Cumplimiento
- Ejecutar pruebas de carga con al menos 3× la demanda promedio estimada y verificar el objetivo p95 de la API de pedidos (<400 ms) desde Ecuador.
- Verificar que la capa de aplicación escala horizontalmente y que una instancia puede detenerse sin interrumpir el servicio.
- Ejecutar pruebas de contrato entre módulos y comprobar que los workers procesan la cola sin duplicar facturas ante reintentos.
- Conservar resultados de pruebas, métricas y trazas como evidencia de aceptación.
