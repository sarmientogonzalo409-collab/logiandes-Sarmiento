# Incidente de conexiones JDBC Keycloak

## Problema identificado

Durante la creacion del realm logiandes se presentaron
errores JDBCConnectionException y EOFException.

## Causa probable

HAProxy mantenia un timeout de 60 segundos para las
conexiones TCP, incompatible con determinadas conexiones
persistentes del pool JDBC de Keycloak.

## Correccion implementada

- Timeout client PostgreSQL RW: 30 minutos.
- Timeout server PostgreSQL RW: 30 minutos.
- Vida maxima de conexiones JDBC: 25 minutos.
- Conservacion de TLS y validacion de certificados.
- Conservacion de las reglas HBA restrictivas.

## Validacion

- Consulta administrativa exitosa despues de 90 segundos.
- Creacion exitosa del realm logiandes.
- Keycloak 2/2 Running.
- Gateway HTTP 200.
- Sin nuevos errores JDBC en los registros revisados.

## Evidencias

- E637-incidente-jdbc-keycloak.txt
- E638-correccion-jdbc-realm.txt

## Riesgo residual

HAProxy y Keycloak mantienen una sola instancia.
La estabilidad a largo plazo requiere pruebas adicionales.
