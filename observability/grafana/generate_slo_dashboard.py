import json
from pathlib import Path

panels = []

def panel(title, expr, unit, x, y, w, h,
          kind="timeseries", thresholds=None):

    item = {
        "id": len(panels) + 1,
        "title": title,
        "type": kind,
        "datasource": {
            "type": "prometheus",
            "uid": "prometheus"
        },
        "gridPos": {
            "x": x, "y": y, "w": w, "h": h
        },
        "targets": [{
            "expr": expr,
            "refId": "A",
            "legendFormat": "{{queue}}{{deployment}}{{alertname}}"
        }],
        "fieldConfig": {
            "defaults": {
                "unit": unit
            },
            "overrides": []
        },
        "options": {}
    }

    if thresholds:
        item["fieldConfig"]["defaults"]["thresholds"] = {
            "mode": "absolute",
            "steps": thresholds
        }

    if kind == "stat":
        item["targets"][0]["instant"] = True
        item["options"]["colorMode"] = "value"

    panels.append(item)


panel(
    "Disponibilidad HTTP - objetivo 99.9%",
    "100 * logiandes:http_availability:30d",
    "percent", 0, 0, 8, 5, "stat",
    [
        {"color": "red", "value": None},
        {"color": "green", "value": 99.9}
    ]
)

panel(
    "Error Budget restante - historial parcial",
    "logiandes:http_error_budget_remaining:30d",
    "percent", 8, 0, 8, 5, "stat",
    [
        {"color": "red", "value": None},
        {"color": "orange", "value": 0},
        {"color": "green", "value": 25}
    ]
)

panel(
    "Latencia API p95",
    "logiandes:api_latency_p95:5m",
    "ms", 16, 0, 8, 5, "stat",
    [
        {"color": "green", "value": None},
        {"color": "red", "value": 400}
    ]
)

panel(
    "Latencia API p95 - objetivo 400 ms",
    "logiandes:api_latency_p95:5m",
    "ms", 0, 5, 12, 8
)

panel(
    "Latencia API p99 - objetivo 1000 ms",
    "logiandes:api_latency_p99:5m",
    "ms", 12, 5, 12, 8
)

panel(
    "Tasa de errores HTTP",
    "100 * logiandes:http_error_ratio:5m",
    "percent", 0, 13, 12, 8
)

panel(
    "Burn Rate - ventana 1 hora",
    "logiandes:http_burn_rate:1h",
    "none", 12, 13, 12, 8
)

panel(
    "Mensajes pendientes RabbitMQ",
    'max by (queue) (rabbitmq_detailed_queue_messages_ready{queue=~".*[.]q"})',
    "short", 0, 21, 12, 8
)

panel(
    "Mensajes Dead Letter Queue",
    'max by (queue) (rabbitmq_detailed_queue_messages_ready{queue=~".*[.]dlq"})',
    "short", 12, 21, 12, 8
)

panel(
    "Replicas disponibles",
    'kube_deployment_status_replicas_available{namespace="logiandes"}',
    "short", 0, 29, 12, 8
)

panel(
    "Alertas activas",
    'ALERTS{project="logiandes",alertstate="firing"}',
    "short", 12, 29, 12, 8
)

dashboard = {
    "uid": "logiandes-slo",
    "title": "LogiAndes - SLI SLO y Error Budget",
    "description": (
        "Disponibilidad HTTP tecnica. "
        "Ventana objetivo 30 dias con historial parcial "
        "del laboratorio."
    ),
    "schemaVersion": 39,
    "version": 1,
    "refresh": "30s",
    "timezone": "browser",
    "tags": ["logiandes", "slo", "proyecto-final"],
    "time": {
        "from": "now-1h",
        "to": "now"
    },
    "panels": panels
}

configmap = {
    "apiVersion": "v1",
    "kind": "ConfigMap",
    "metadata": {
        "name": "logiandes-slo-dashboard",
        "namespace": "monitoring",
        "labels": {
            "grafana_dashboard": "1"
        }
    },
    "data": {
        "logiandes-slo.json": json.dumps(dashboard)
    }
}

base = Path("observability/grafana")

(base / "logiandes-slo.json").write_text(
    json.dumps(dashboard, indent=2)
)

(base / "logiandes-slo-configmap.json").write_text(
    json.dumps(configmap, indent=2)
)

print("DASHBOARD GENERADO")
print("PANELES:", len(panels))
print("UID: logiandes-slo")
