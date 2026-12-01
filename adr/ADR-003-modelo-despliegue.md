# ADR-003: Modelo de despliegue y regiones

- **Estado:** Aceptado con condición previa de revisión legal
- **Fecha:** 2026-11-30
- **Responsable:** Gonzalo Sarmiento

## Contexto
LogiAndes opera en Quito, Guayaquil y Cuenca y trata datos de clientes, destinatarios y ubicación de conductores. El caso no impone proveedor cloud ni define presupuesto, residencia de datos o latencia medida.

## Decisión
Usar **AWS como referencia técnica**, con `sa-east-1` (São Paulo) como región primaria y `us-east-1` como recuperación warm standby. Distribuir la carga primaria en al menos dos zonas de disponibilidad. La decisión es una hipótesis de diseño, no una contratación ni una conclusión de cumplimiento. Antes de datos reales se debe validar latencia desde Ecuador, costos, requisitos contractuales y transferencias internacionales conforme a LOPDP y normativa aplicable.

## Alternativas consideradas
1. **Infraestructura local en Ecuador:** facilita control de residencia y puede reducir latencia local, pero exige capacidad de alta disponibilidad, energía, conectividad y operación propia.
2. **Modelo híbrido:** permite conservar ciertos datos/sistemas localmente y usar nube para elasticidad; reduce algunos riesgos de residencia, pero añade complejidad de integración y operación.
3. **Nube pública en una sola región:** reduce complejidad y costo respecto a multi-región, pero no cubre un desastre regional.
4. **Nube pública multi-región (seleccionada como hipótesis):** mejora recuperación regional y disponibilidad de servicios administrados, a cambio de costo, latencia interregional y obligaciones de gobierno/transferencia.

## Consecuencias
- No se deben cargar datos personales reales hasta completar la evaluación de privacidad y transferencia.
- Se deben medir p95/p99 desde las tres ciudades y realizar estimación de costos por entorno.
- La selección de región debe revisarse si la latencia o la normativa no satisfacen los requisitos.

## Cumplimiento
- Antes de producción, obtener revisión documentada del responsable de privacidad/jurídico sobre residencia, finalidad, encargados y transferencias internacionales de datos personales.
- Medir latencia p95/p99 desde Quito, Guayaquil y Cuenca y comparar con los objetivos de rendimiento.
- Elaborar una estimación de costos por ambiente y región, incluyendo transferencia interregional, respaldos y warm standby.
- Mantener la región como decisión provisional hasta completar las verificaciones legales, de latencia y costo; no cargar datos personales reales antes de la aprobación correspondiente.
