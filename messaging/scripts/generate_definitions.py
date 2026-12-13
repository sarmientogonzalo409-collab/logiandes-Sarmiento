import json
from pathlib import Path

vhost = "logiandes"

domains = {
    "rastreo": [
        ("logiandes.events", "pedido.creado.v1"),
        ("logiandes.events", "pedido.confirmado.v1"),
        ("logiandes.events", "pedido.cancelado.v1")
    ],
    "facturacion": [
        ("logiandes.events", "pedido.confirmado.v1")
    ],
    "notificaciones": [
        ("logiandes.events", "pedido.confirmado.v1"),
        ("logiandes.events", "pedido.cancelado.v1")
    ],
    "orquestador": [
        ("logiandes.events", "pedido.creado.v1"),
        ("logiandes.events", "credito.*.v1"),
        ("logiandes.events", "vehiculo.*.v1")
    ],
    "credito": [
        ("logiandes.commands", "credito.reservar.v1"),
        ("logiandes.commands", "credito.liberar.v1")
    ],
    "despacho": [
        ("logiandes.commands", "vehiculo.asignar.v1"),
        ("logiandes.commands", "vehiculo.liberar.v1")
    ]
}

definitions = {
    "vhosts": [{"name": vhost}],
    "exchanges": [],
    "queues": [],
    "bindings": [],
    "policies": []
}

for name, exchange_type in [
    ("logiandes.events", "topic"),
    ("logiandes.commands", "direct"),
    ("logiandes.retry", "direct"),
    ("logiandes.resume", "direct"),
    ("logiandes.dlx", "direct")
]:
    definitions["exchanges"].append({
        "name": name,
        "vhost": vhost,
        "type": exchange_type,
        "durable": True,
        "auto_delete": False,
        "internal": False,
        "arguments": {}
    })

def queue(name):
    definitions["queues"].append({
        "name": name,
        "vhost": vhost,
        "durable": True,
        "auto_delete": False,
        "arguments": {
            "x-queue-type": "quorum",
            "x-quorum-initial-group-size": 3
        }
    })

def bind(exchange, destination, key):
    definitions["bindings"].append({
        "source": exchange,
        "vhost": vhost,
        "destination": destination,
        "destination_type": "queue",
        "routing_key": key,
        "arguments": {}
    })

def policy(name, pattern, settings):
    definitions["policies"].append({
        "name": name,
        "vhost": vhost,
        "pattern": pattern,
        "apply-to": "quorum_queues",
        "priority": 10,
        "definition": settings
    })

for domain, routes in domains.items():
    main = f"{domain}.q"
    dlq = f"{domain}.dlq"

    queue(main)
    queue(dlq)

    for exchange, key in routes:
        bind(exchange, main, key)

    bind("logiandes.dlx", dlq, domain)
    bind("logiandes.resume", main, domain)

    policy(
        f"{domain}-business",
        rf"^{domain}\.q$",
        {
            "delivery-limit": 5,
            "dead-letter-exchange": "logiandes.dlx",
            "dead-letter-routing-key": domain,
            "dead-letter-strategy": "at-least-once",
            "overflow": "reject-publish"
        }
    )

    for seconds in [5, 30, 120]:
        retry = f"{domain}.retry.{seconds}s"

        queue(retry)

        bind(
            "logiandes.retry",
            retry,
            f"{domain}.{seconds}"
        )

        policy(
            f"{domain}-retry-{seconds}",
            rf"^{domain}\.retry\.{seconds}s$",
            {
                "message-ttl": seconds * 1000,
                "dead-letter-exchange":
                    "logiandes.resume",
                "dead-letter-routing-key": domain,
                "dead-letter-strategy":
                    "at-least-once",
                "overflow": "reject-publish"
            }
        )

path = Path(
    "messaging/definitions/definitions.json"
)

path.write_text(
    json.dumps(definitions, indent=2)
)

print("Definiciones generadas correctamente")
print("Exchanges:", len(definitions["exchanges"]))
print("Colas:", len(definitions["queues"]))
print("Bindings:", len(definitions["bindings"]))
print("Politicas:", len(definitions["policies"]))
print("Archivo:", path)
