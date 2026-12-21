import json
from pathlib import Path

selector = (
    'destination_workload="pedidos",'
    'destination_workload_namespace="logiandes",'
    'reporter="destination"'
)

total = (
    'istio_requests_total{'
    + selector
    + ',response_code=~"2..|3..|5..|0"}'
)

errors = (
    'istio_requests_total{'
    + selector
    + ',response_code=~"5..|0"}'
)

windows = ["5m", "30m", "1h", "2h", "6h", "24h", "3d", "30d"]

records = []
alerts = []

for w in windows:

    denominator = f"sum(increase({total}[{w}]))"

    numerator = (
        f"(sum(increase({errors}[{w}])) or vector(0))"
    )

    records.append({
        "record": f"logiandes:http_error_ratio:{w}",
        "expr": (
            f"({numerator} / {denominator}) "
            f"and ({denominator} > 0)"
        )
    })

    records.append({
        "record": f"logiandes:http_burn_rate:{w}",
        "expr": f"logiandes:http_error_ratio:{w} / 0.001"
    })

records.extend([
    {
        "record": "logiandes:http_availability:30d",
        "expr": "1 - logiandes:http_error_ratio:30d"
    },
    {
        "record": "logiandes:http_error_budget_remaining:30d",
        "expr": "100 * (1 - logiandes:http_burn_rate:30d)"
    }
])

for percentile in [95, 99]:

    records.append({
        "record": f"logiandes:api_latency_p{percentile}:5m",
        "expr": (
            f"histogram_quantile({percentile / 100}, "
            "sum by (le) (rate("
            "istio_request_duration_milliseconds_bucket{"
            + selector
            + ',response_code=~"2..|3.."}[5m])))'
        )
    })


def alert(name, expr, duration, severity, description):

    alerts.append({
        "alert": name,
        "expr": expr,
        "for": duration,
        "labels": {
            "severity": severity,
            "project": "logiandes"
        },
        "annotations": {
            "summary": description
        }
    })


for name, long, short, threshold, severity in [
    ("Critical", "1h", "5m", 14.4, "critical"),
    ("High", "6h", "30m", 6, "critical"),
    ("Moderate", "24h", "2h", 3, "warning"),
    ("Sustained", "3d", "6h", 1, "warning")
]:

    alert(
        f"LogiAndesSLOBurnRate{name}",
        f"logiandes:http_burn_rate:{long} > {threshold} "
        f"and logiandes:http_burn_rate:{short} > {threshold}",
        "1m",
        severity,
        f"Consumo acelerado del presupuesto de errores: {threshold}x"
    )

alert(
    "LogiAndesAPIHighLatency",
    "logiandes:api_latency_p95:5m > 400",
    "5m",
    "warning",
    "Latencia API p95 superior a 400 ms"
)

alert(
    "LogiAndesAPIUnavailable",
    'kube_deployment_status_replicas_available{'
    'namespace="logiandes",deployment="pedidos"} == 0',
    "1m",
    "critical",
    "API Pedidos sin replicas disponibles"
)

alert(
    "LogiAndesReplicasUnavailable",
    'kube_deployment_status_replicas_unavailable{'
    'namespace="logiandes"} > 0',
    "2m",
    "warning",
    "Replicas solicitadas no disponibles"
)

alert(
    "LogiAndesRabbitMQBacklog",
    'max by (queue) (rabbitmq_detailed_queue_messages_ready'
    '{queue=~".*[.]q"}) > 100',
    "2m",
    "warning",
    "Acumulacion sostenida de mensajes RabbitMQ"
)

alert(
    "LogiAndesRabbitMQNoConsumers",
    'max by (queue) (rabbitmq_detailed_queue_messages_ready'
    '{queue=~".*[.]q"}) > 0 '
    'and on(queue) '
    'max by (queue) (rabbitmq_detailed_queue_consumers'
    '{queue=~".*[.]q"}) == 0',
    "2m",
    "critical",
    "Mensajes pendientes sin consumidores activos"
)

alert(
    "LogiAndesDLQIncrease",
    'max by (queue) (rabbitmq_detailed_queue_messages_ready'
    '{queue=~".*[.]dlq"}) '
    '- min_over_time((max by (queue) '
    '(rabbitmq_detailed_queue_messages_ready'
    '{queue=~".*[.]dlq"}))[15m:15s]) > 0',
    "30s",
    "warning",
    "Incremento de mensajes en Dead Letter Queue"
)

manifest = {
    "apiVersion": "monitoring.coreos.com/v1",
    "kind": "PrometheusRule",
    "metadata": {
        "name": "logiandes-slo",
        "namespace": "monitoring",
        "labels": {
            "release": "monitoring"
        }
    },
    "spec": {
        "groups": [
            {
                "name": "logiandes.sli",
                "interval": "30s",
                "rules": records
            },
            {
                "name": "logiandes.alerts",
                "interval": "30s",
                "rules": alerts
            }
        ]
    }
}

path = Path("observability/alerts/logiandes-slo.json")
path.write_text(json.dumps(manifest, indent=2) + "\n")

print("ARCHIVO:", path)
print("RECORDING RULES:", len(records))
print("ALERTAS:", len(alerts))
print("RESULTADO: CONFIGURACION GENERADA")
