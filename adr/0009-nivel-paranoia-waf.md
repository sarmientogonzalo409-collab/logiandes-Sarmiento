# ADR-009: Nivel de paranoia OWASP CRS

- **Estado:** Aceptado para laboratorio
- **Fecha:** 2026-12-13
- **Responsable:** Gonzalo Sarmiento

## Contexto

LogiAndes requiere proteger sus endpoints HTTP
contra ataques de inyeccion y solicitudes
maliciosas sin afectar el trafico legitimo.

## Decision

Implementar ModSecurity con OWASP CRS PL1.

Configuracion:

- SecRuleEngine On.
- Umbral inbound: 5.
- Umbral outbound: 4.
- Rate limiting: 50 solicitudes/s por IP.
- Burst: 20.
- Respuesta HTTP 429 ante exceso de solicitudes.

## Alternativas consideradas

1. PL1: nivel inicial de proteccion.
2. PL2: mayor cobertura y necesidad de ajustes.
3. PL3 y PL4: inspeccion mas estricta con
   mayor riesgo de falsos positivos.

## Justificacion

PL1 permite establecer una linea base funcional
y detectar los ataques evaluados en el laboratorio.

Durante la fase inicial DetectionOnly no se
observaron falsos positivos en seis solicitudes
legitimas de negocio.

Posteriormente, el flujo OAuth2 PKCE activo
la regla SSRF 934110 sobre redirect_uri.

Se incorporaron dos exclusiones condicionadas
para los endpoints auth y token de Keycloak.

Las exclusiones se limitan al cliente portal,
al redirect autorizado y a los metodos
y condiciones correspondientes.

## Consecuencias

- Se conserva la inspeccion general OWASP CRS.
- Las exclusiones son persistentes mediante ConfigMap.
- No se desactiva globalmente la regla 934110.
- Se requieren pruebas adicionales antes de
  aumentar el nivel de paranoia.

## Cumplimiento

- E615 y E616: Evaluacion DetectionOnly.
- E617 y E618: Activacion del bloqueo.
- E619 y E620: SQL Injection y XSS.
- E647: Falso positivo PKCE.
- E649 y E653: Exclusiones y configuracion.
- E655: Regresion SQL Injection y XSS.
- E658: Rate limiting definitivo.

## Riesgo residual

PL1 no garantiza cobertura universal de ataques.
Las exclusiones deben revisarse cuando cambien
los clientes OAuth2 o las URI autorizadas.
