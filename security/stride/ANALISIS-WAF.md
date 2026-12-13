# Analisis de falsos positivos OWASP CRS

## Configuracion inicial

- ModSecurity v3.0.17.
- OWASP CRS v4.
- Nivel de paranoia: PL1.
- Modo inicial: DetectionOnly.
- Umbral de anomalias entrantes: 5.
- Umbral de anomalias salientes: 4.
- Reglas cargadas: 864.

## Resultados

Solicitudes legitimas ejecutadas: 6.
Solicitudes exitosas HTTP 201: 6.
Falsos positivos observados: 0.
Exclusiones aplicadas: 0.

Se evaluaron nombres comerciales con apostrofes,
parentesis, guiones y caracteres especiales.

## Decision

Mantener PL1 y los umbrales originales.
No aplicar exclusiones de reglas.
Activar SecRuleEngine On.
Repetir las pruebas de trafico legitimo.

## Limitaciones

Los resultados corresponden exclusivamente a
los seis escenarios evaluados.

## Evidencias

- E615: Trafico legitimo.
- E616: Auditoria en modo deteccion.

## Actualizacion - 2026-12-13

### Falsos positivos durante OAuth2 PKCE

Se identificaron dos bloqueos HTTP 403
durante el flujo Authorization Code.

- Endpoint /auth: solicitud GET.
- Endpoint /token: solicitud POST.
- Regla OWASP CRS: 934110.
- Variable: ARGS:redirect_uri.
- Valor legitimo: http://localhost:8765/callback.
- Puntuacion de anomalia: 5.
- Regla de bloqueo: 949110.

### Tratamiento

Se incorporaron las reglas personalizadas
10001 y 10002 mediante un ConfigMap.

La primera opera en phase 1.
La segunda opera en phase 2.

Se conserva SecRuleEngine On y PL1.
No se desactiva globalmente la regla 934110.

### Validacion posterior

- Authorization Code PKCE: exitoso.
- Emision de JWT: HTTP 200.
- SQL Injection: HTTP 403.
- XSS: HTTP 403.
- Trafico legitimo health: HTTP 200.

### Evidencias adicionales

- E647: Identificacion del falso positivo.
- E649: Primera exclusion.
- E650: Autenticacion PKCE.
- E653: Configuracion definitiva.
- E655: Regresion WAF.

La decision inicial de no aplicar exclusiones
fue actualizada tras identificar los falsos
positivos en el flujo OAuth2.
