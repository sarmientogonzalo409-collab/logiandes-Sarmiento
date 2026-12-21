import json
import uuid

from datetime import datetime, timezone
from pathlib import Path

from jsonschema import validate, FormatChecker
from psycopg.types.json import Jsonb
from services.common.tracing import get_trace_headers

ROOT = Path(__file__).resolve().parents[2]

SCHEMA = json.loads(
    (ROOT / "services/schemas/message-v1.json").read_text()
)

def create_message(pedido_id, message_type, source, data):

    message = {
        "message_id": str(uuid.uuid4()),
        "pedido_id": str(pedido_id),
        "type": message_type,
        "version": 1,
        "source": source,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": data
    }

    validate(
        instance=message,
        schema=SCHEMA,
        format_checker=FormatChecker()
    )

    return message


def add_outbox(
    cursor,
    pedido_id,
    message_type,
    source,
    data,
    exchange="logiandes.events"
):

    message = create_message(
        pedido_id,
        message_type,
        source,
        data
    )

    cursor.execute("""
        INSERT INTO tarea5.outbox (
            message_id,
            pedido_id,
            exchange,
            routing_key,
            payload,
            trace_context
        )
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (
        message["message_id"],
        str(pedido_id),
        exchange,
        message_type,
        Jsonb(message),
        Jsonb(get_trace_headers())
    ))

    return message
