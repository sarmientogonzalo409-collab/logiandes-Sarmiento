import json
import time
import logging
import pika

from opentelemetry import trace
from services.common.tracing import (
    setup_tracing,
    extract_trace_context,
    get_trace_headers
)

from services.common.worker_health import WorkerHealth
from services.common.db import get_connection
from services.common.rabbitmq import get_rabbit_connection

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

logger = logging.getLogger("outbox")
tracer = setup_tracing("outbox")
logging.getLogger("pika").setLevel(logging.WARNING)

for handler in logging.getLogger().handlers:
    handler.setFormatter(logging.Formatter(
        "%(asctime)s %(levelname)s "
        "trace_id=%(trace_id)s "
        "span_id=%(span_id)s %(message)s",
        defaults={
            "trace_id": "-",
            "span_id": "-"
        }
    ))



def publish_pending(channel):

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT message_id,
                       exchange,
                       routing_key,
                       payload,
                       trace_context
                FROM tarea5.outbox
                WHERE publicado_en IS NULL
                ORDER BY creado_en, message_id
                LIMIT 100
                FOR UPDATE SKIP LOCKED
            """)

            rows = cur.fetchall()

            for message_id, exchange, routing_key, payload, trace_context in rows:

                parent = extract_trace_context(trace_context)

                with tracer.start_as_current_span(
                    "rabbitmq.publish",
                    context=parent,
                    kind=trace.SpanKind.PRODUCER,
                    record_exception=False,
                    set_status_on_exception=True
                ) as span:

                    span.set_attribute(
                        "messaging.system", "rabbitmq"
                    )

                    span.set_attribute(
                        "messaging.destination.name", exchange
                    )

                    span.set_attribute(
                        "messaging.operation.name", "publish"
                    )

                    span.set_attribute(
                        "messaging.rabbitmq.destination.routing_key",
                        routing_key
                    )

                    channel.basic_publish(
                        exchange=exchange,
                        routing_key=routing_key,
                        body=json.dumps(payload).encode("utf-8"),
                        properties=pika.BasicProperties(
                            message_id=str(message_id),
                            content_type="application/json",
                            delivery_mode=2,
                            type=routing_key,
                            correlation_id=payload["pedido_id"],
                            headers=get_trace_headers()
                        ),
                        mandatory=True
                    )

                    cur.execute("""
                        UPDATE tarea5.outbox
                        SET publicado_en = clock_timestamp(),
                            intentos = intentos + 1
                        WHERE message_id = %s
                    """, (message_id,))

                    logger.info(
                        "BROKER CONFIRM message_id=%s tipo=%s",
                        message_id,
                        routing_key
                    )


    return len(rows)


def main():

    health = WorkerHealth()
    health.start()

    logger.info("INICIANDO OUTBOX RELAY")

    while True:

        connection = None

        try:
            connection = get_rabbit_connection("outbox")

            channel = connection.channel()
            channel.confirm_delivery()

            logger.info("PUBLISHER CONFIRMS HABILITADOS")

            while True:

                total = publish_pending(channel)
                health.set_ready(True)

                if total:
                    logger.info(
                        "TRANSACCION CONFIRMADA: %s mensajes",
                        total
                    )
                else:
                    connection.sleep(0.2)

        except KeyboardInterrupt:
            health.set_ready(False)
            logger.info("OUTBOX RELAY DETENIDO")
            return

        except Exception as exc:
            health.set_ready(False)
            logger.error("ERROR OUTBOX: %s", exc)
            time.sleep(3)

        finally:
            health.set_ready(False)
            if connection and connection.is_open:
                try:
                    connection.close()
                except Exception:
                    pass


if __name__ == "__main__":
    main()
