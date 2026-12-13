import os
import ssl
import pika

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def get_rabbit_connection(service):

    password = (
        ROOT / f"messaging/secrets/{service}.password"
    ).read_text().strip()

    context = ssl.create_default_context(
        cafile=str(ROOT / "messaging/tls/ca.crt")
    )

    context.minimum_version = ssl.TLSVersion.TLSv1_2

    credentials = pika.PlainCredentials(
        f"svc_{service}",
        password
    )

    parameters = pika.ConnectionParameters(
        host=os.getenv("RABBITMQ_HOST", "172.21.0.2"),
        port=int(os.getenv("RABBITMQ_PORT", "30671")),
        virtual_host="logiandes",
        credentials=credentials,
        ssl_options=pika.SSLOptions(
            context,
            "logiandes-rabbitmq.logiandes.svc.cluster.local"
        ),
        heartbeat=60,
        blocked_connection_timeout=30,
        connection_attempts=3,
        retry_delay=2,
        socket_timeout=5
    )

    return pika.BlockingConnection(parameters)
