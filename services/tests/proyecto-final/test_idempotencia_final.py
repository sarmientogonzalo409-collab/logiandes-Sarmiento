import json
import pika

from services.common.db import get_connection
from services.common.rabbitmq import get_rabbit_connection

with get_connection() as conn:
    with conn.cursor() as cur:

        cur.execute("""
            SELECT o.message_id,
                   o.exchange,
                   o.routing_key,
                   o.payload
            FROM tarea5.outbox o
            JOIN tarea5.pedidos p
                ON p.id = o.pedido_id
            WHERE p.referencia = 'PF-KEDA-4fa995c3-NORMAL'
              AND o.routing_key = 'pedido.confirmado.v1'
        """)

        message_id, exchange, routing_key, payload = cur.fetchone()


assert str(message_id) == "309a4e74-190b-4b05-aebc-a62d6e432475"
assert payload["message_id"] == str(message_id)

print("EVENTO ORIGINAL:", message_id)
print("EXCHANGE:", exchange)
print("ROUTING KEY:", routing_key)

connection = get_rabbit_connection("outbox")


try:

    channel = connection.channel()
    channel.confirm_delivery()

    for i in range(5):

        channel.basic_publish(
            exchange=exchange,
            routing_key=routing_key,
            body=json.dumps(payload).encode("utf-8"),
            properties=pika.BasicProperties(
                message_id=str(message_id),
                content_type="application/json",
                delivery_mode=2,
                type=routing_key,
                correlation_id=payload["pedido_id"]
            ),
            mandatory=True
        )

        print(
            f"DUPLICADO {i+1} PUBLICADO: {message_id}"
        )

finally:
    connection.close()

print("PRUEBA DE PUBLICACION DUPLICADA FINALIZADA")
