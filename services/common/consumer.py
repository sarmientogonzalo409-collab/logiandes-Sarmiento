import json
import time
import logging
import pika

from jsonschema import validate, FormatChecker
from services.common.messages import SCHEMA
from services.common.db import get_connection
from services.common.rabbitmq import get_rabbit_connection

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

logging.getLogger("pika").setLevel(logging.WARNING)

RETRY_DELAYS = [5, 30, 120]


def process_message(service, message, handler):

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                INSERT INTO tarea5.inbox (
                    consumidor,
                    message_id,
                    pedido_id,
                    tipo_evento
                )
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (
                    consumidor, message_id
                ) DO NOTHING
                RETURNING message_id
            """, (
                service,
                message["message_id"],
                message["pedido_id"],
                message["type"]
            ))

            if cur.fetchone() is None:
                return False

            handler(cur, message)

    return True


from services.common.worker_health import WorkerHealth


def run_consumer(service, handler):
    health = WorkerHealth()
    health.start()

    logger = logging.getLogger(service)

    while True:

        connection = None

        try:

            connection = get_rabbit_connection(service)

            channel = connection.channel()
            channel.basic_qos(prefetch_count=20)
            channel.confirm_delivery()

            def callback(ch, method, properties, body):

                headers = dict(properties.headers or {})
                attempt = int(headers.get("x-retry-count", 0))

                try:

                    message = json.loads(body)

                    validate(
                        instance=message,
                        schema=SCHEMA,
                        format_checker=FormatChecker()
                    )

                    if properties.message_id != message["message_id"]:
                        raise ValueError("message_id inconsistente")

                    processed = process_message(
                        service, message, handler
                    )

                    ch.basic_ack(
                        delivery_tag=method.delivery_tag
                    )

                    if processed:
                        logger.info(
                            "ACK PROCESADO id=%s tipo=%s",
                            message["message_id"],
                            message["type"]
                        )
                    else:
                        logger.info(
                            "ACK DUPLICADO IGNORADO id=%s",
                            message["message_id"]
                        )

                except Exception as exc:

                    logger.error(
                        "ERROR PROCESAMIENTO id=%s error=%s",
                        properties.message_id,
                        exc
                    )

                    if attempt < len(RETRY_DELAYS):

                        delay = RETRY_DELAYS[attempt]

                        headers["x-retry-count"] = attempt + 1

                        ch.basic_publish(
                            exchange="logiandes.retry",
                            routing_key=f"{service}.{delay}",
                            body=body,
                            properties=pika.BasicProperties(
                                message_id=properties.message_id,
                                correlation_id=properties.correlation_id,
                                content_type="application/json",
                                delivery_mode=2,
                                type=properties.type,
                                headers=headers
                            ),
                            mandatory=True
                        )

                        ch.basic_ack(
                            delivery_tag=method.delivery_tag
                        )

                        logger.warning(
                            "RETRY %ss id=%s intento=%s",
                            delay,
                            properties.message_id,
                            attempt + 1
                        )

                    else:

                        ch.basic_nack(
                            delivery_tag=method.delivery_tag,
                            requeue=False
                        )

                        logger.error(
                            "DLQ id=%s reintentos agotados",
                            properties.message_id
                        )

            channel.basic_consume(
                queue=f"{service}.q",
                on_message_callback=callback,
                auto_ack=False
            )

            logger.info(
                "CONSUMIDOR ACTIVO cola=%s.q prefetch=20 ACK=manual",
                service
            )

            health.set_ready(True)
            channel.start_consuming()
            health.set_ready(False)

        except KeyboardInterrupt:
            health.set_ready(False)
            logger.info("CONSUMIDOR DETENIDO")
            return

        except Exception as exc:
            logger.error("ERROR CONSUMIDOR: %s", exc)
            health.set_ready(False)
            time.sleep(3)

        finally:
            health.set_ready(False)
            if connection and connection.is_open:
                try:
                    connection.close()
                except Exception:
                    pass
