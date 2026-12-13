import json
import pika
import uuid

from services.common.messages import create_message
from services.common.rabbitmq import get_rabbit_connection

pedido_id = "640745a0-7886-4aac-b46a-002c0a0c8eeb"

message = create_message(
    pedido_id,
    "prueba.error.v1",
    "test",
    {
        "motivo": "Fallo controlado para validar retry y DLQ"
    }
)

connection = get_rabbit_connection("rastreo")

try:
    channel = connection.channel()
    channel.confirm_delivery()

    channel.basic_publish(
        exchange="logiandes.retry",
        routing_key="rastreo.5",
        body=json.dumps(message).encode("utf-8"),
        properties=pika.BasicProperties(
            message_id=message["message_id"],
            correlation_id=pedido_id,
            content_type="application/json",
            delivery_mode=2,
            type=message["type"],
            headers={"x-retry-count": 0}
        ),
        mandatory=True
    )

    print("MENSAJE DE PRUEBA PUBLICADO")
    print("MESSAGE_ID:", message["message_id"])
    print("DESTINO: rastreo.retry.5s")
    print("RESULTADO FINAL ESPERADO: rastreo.dlq")

finally:
    connection.close()
