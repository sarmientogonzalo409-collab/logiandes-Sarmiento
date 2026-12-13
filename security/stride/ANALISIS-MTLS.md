# Validacion mTLS STRICT

## Incidente

Al activar PeerAuthentication STRICT se presentaron
respuestas HTTP 503 entre Gateway y Pedidos.

Los registros de Envoy mostraron:
NR filter_chain_not_found.

Las metricas iniciales indicaban:
connection_security_policy="none".

## Correccion

Se configuro DestinationRule ISTIO_MUTUAL para Pedidos.

Se corrigio el encabezado Host de Nginx utilizando
pedidos.logiandes.svc.cluster.local:8050.

## Resultados

- Cinco solicitudes HTTP 200 consecutivas.
- Autenticacion mutua confirmada mediante metricas.
- Identidades SPIFFE de origen y destino verificadas.
- connection_security_policy="mutual_tls".
- Politica STRICT permanece activa.

## Excepciones

El puerto 8443 del Gateway utiliza HTTPS nativo.
RabbitMQ y PostgreSQL conservan TLS propio.

## Evidencia

E626-mtls-strict.txt

## Limitaciones

La comunicacion mTLS Gateway-Pedidos fue validada.
Quedan pendientes las pruebas de rechazo de clientes
sin mTLS y las politicas de autorizacion por identidad.
