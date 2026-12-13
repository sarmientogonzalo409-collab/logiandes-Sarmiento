import pika

from services.common.rabbitmq import get_rabbit_connection


def test(service, action, allowed, description):

    conn = get_rabbit_connection(service)

    try:
        channel = conn.channel()
        action(channel)
        granted = True

    except pika.exceptions.ChannelClosedByBroker as exc:

        if exc.reply_code != 403:
            raise

        granted = False

    finally:
        if conn.is_open:
            conn.close()

    correct = granted == allowed

    print(
        f"{service}: {description} | "
        f"{'PERMITIDO' if granted else 'DENEGADO'} | "
        f"{'OK' if correct else 'ERROR'}"
    )

    return correct


results = []

for service in [
    "rastreo",
    "facturacion",
    "notificaciones",
    "credito",
    "despacho",
    "orquestador"
]:

    results.append(test(
        service,
        lambda ch, svc=service: ch.basic_get(
            queue=f"{svc}.q",
            auto_ack=False
        ),
        True,
        "Acceso a cola propia"
    ))

    other = (
        "facturacion"
        if service == "rastreo"
        else "rastreo"
    )

    results.append(test(
        service,
        lambda ch, q=other: ch.basic_get(
            queue=f"{q}.q",
            auto_ack=False
        ),
        False,
        "Acceso a cola ajena"
    ))

results.append(test(
    "outbox",
    lambda ch: ch.basic_get(
        queue="rastreo.q",
        auto_ack=False
    ),
    False,
    "Consumo no autorizado"
))

results.append(test(
    "rastreo",
    lambda ch: ch.queue_declare(
        queue="prueba.no.autorizada"
    ),
    False,
    "Creacion de cola no autorizada"
))

results.append(test(
    "pedidos",
    lambda ch: ch.basic_publish(
        exchange="logiandes.events",
        routing_key="prueba.no.autorizada.v1",
        body=b"test"
    ) or ch.queue_declare(
        queue="rastreo.q",
        passive=True
    ),
    False,
    "Publicacion directa no autorizada"
))

print(f"PRUEBAS CORRECTAS: {sum(results)}/{len(results)}")

if not all(results):
    raise SystemExit(1)
