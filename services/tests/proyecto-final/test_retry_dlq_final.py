import json
import uuid
import pika

from services.common.messages import create_message
from services.common.rabbitmq import get_rabbit_connection

pedido_id = str(uuid.uuid4())

message = create_message(
    pedido_id,
    "pedido.confirmado.v1",
    "rastreo",
    {
        "estado": "CONFIRMADO",
        "motivo": "PF-RETRY-DLQ-FALLO-CONTROLADO"
    }
)

amqp_id = str(uuid.uuid4())

assert amqp_id != message["message_id"]

print("===== PRUEBA RETRY Y DLQ =====")
print("PEDIDO_ID:", pedido_id)
print("JSON_MESSAGE_ID:", message["message_id"])
print("AMQP_MESSAGE_ID:", amqp_id)
print("ERROR ESPERADO: message_id inconsistente")

connection = get_rabbit_connection("rastreo")

try:
    channel = connection.channel()
    channel.confirm_delivery()

    channel.basic_publish(
        exchange="logiandes.retry",
        routing_key="rastreo.5",
        body=json.dumps(message).encode("utf-8"),
        properties=pika.BasicProperties(
            message_id=amqp_id,
            correlation_id=pedido_id,
            content_type="application/json",
            delivery_mode=2,
            type=message["type"],
            headers={"x-retry-count": 0}
        ),
        mandatory=True
    )

    print("BROKER CONFIRM: OK")
    print("COLA INICIAL: rastreo.retry.5s")
    print("DESTINO ESPERADO: rastreo.dlq")

finally:
    connection.close()
