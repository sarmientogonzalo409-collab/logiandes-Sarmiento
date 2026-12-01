# ADR-002: Estrategia de recuperación ante desastres

- **Estado:** Aceptado como línea base académica
- **Fecha:** 2026-11-30
- **Responsable:** Gonzalo Sarmiento

## Contexto
El servidor físico de Quito sufrió una interrupción de nueve horas y los respaldos semanales se almacenaban en la misma oficina. La pérdida de pedidos confirmados tendría impacto operativo, financiero y de atención al cliente.

## Decisión
Adoptar **Multi-AZ en la región primaria y warm standby en una segunda región**, con replicación/respaldos regionales, copias punto en el tiempo, versionado de objetos y runbooks de failover/failback. Objetivos iniciales: base transaccional RTO ≤30 min y RPO ≤1 min local / ≤5 min regional; rastreo RTO ≤2 h y RPO ≤5 min; documentos RTO ≤4 h y RPO ≤15 min. Estos objetivos deben validarse mediante ejercicios.

## Alternativas consideradas
1. **Backup/restore:** menor costo permanente, pero recuperación más lenta y mayor RTO.
2. **Pilot light:** mantiene servicios y datos esenciales con costo menor que warm standby, aunque requiere más tiempo de escalado y activación.
3. **Warm standby (seleccionada):** mantiene una capacidad mínima operativa y datos replicados; reduce el tiempo de recuperación a cambio de costo continuo.
4. **Activo-activo:** ofrece continuidad potencialmente superior, pero incrementa costo y complejidad de consistencia, conflictos y operación.

## Consecuencias
- Se requiere automatizar copias, retención, cifrado y verificación de restauración.
- El runbook debe cubrir DNS, credenciales de emergencia, conmutación y retorno.
- La réplica no sustituye pruebas de restauración ni garantiza por sí sola RTO/RPO.

## Cumplimiento
- Realizar trimestralmente un ejercicio documentado de restauración y conmutación regional.
- Medir el tiempo real de recuperación y la antigüedad de los datos recuperados; comparar los resultados con los RTO/RPO definidos para cada almacén.
- Verificar integridad de copias, cifrado, versionado y disponibilidad de credenciales/runbooks de emergencia.
- Registrar evidencias, desviaciones y acciones correctivas; la decisión no se considera validada hasta demostrar los objetivos en un ejercicio.
