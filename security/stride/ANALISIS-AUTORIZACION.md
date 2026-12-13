# Autorizacion basada en identidad de servicio

## Objetivo

Aplicar el principio de minimo privilegio mediante
identidades SPIFFE, mTLS STRICT y AuthorizationPolicy.

## Politicas implementadas

Gateway -> Pedidos:
- Identidad autorizada: SA gateway.
- Puerto: 8050.

Pedidos -> Facturacion:
- Identidad autorizada: SA pedidos.
- Puerto: 8051.
- Metodo: GET.
- Ruta: /facturas/*.

## Resultados experimentales

1. Pedidos hacia Facturacion:
   HTTP 200.
   Consulta de factura exitosa.

2. Notificaciones hacia Facturacion:
   HTTP 403.
   RBAC: access denied.
   Identidad autenticada, pero no autorizada.

3. Pod sin mTLS hacia Facturacion:
   ConnectionResetError.
   Envoy: NR filter_chain_not_found.
   Conexion rechazada antes de alcanzar la aplicacion.

## Evidencias

- E631-acceso-autorizado-facturacion.txt
- E632-rechazo-identidad-no-autorizada.txt
- E633-rechazo-sin-mtls.txt
- E634-metricas-autorizacion-facturacion.txt

## Riesgos residuales

- Cuenta PostgreSQL compartida entre microservicios.
- Compromiso potencial de una identidad autorizada.
- Infraestructura Kubernetes de un solo nodo.
- Acceso administrativo al cluster.

## Conclusion

Los controles implementados demuestran autenticacion
mutua y autorizacion basada en identidad de servicio,
con rechazo de conexiones sin mTLS y de identidades
no autorizadas.
