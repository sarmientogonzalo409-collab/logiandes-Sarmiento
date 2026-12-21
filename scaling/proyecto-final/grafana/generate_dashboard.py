import json
import os
from pathlib import Path

UID = os.environ.get("PROM_UID")

if not UID:
    raise SystemExit("ERROR: PROM_UID no definido")

DS = {"type": "prometheus", "uid": UID}

panels = []

HTTP = 'namespace="logiandes",reporter="destination",destination_workload="pedidos"'

RMQ = 'namespace="logiandes",vhost="logiandes"'

DEP = 'namespace="logiandes"'

HPA = 'namespace="logiandes"'

WORKERS = 'namespace="logiandes",deployment=~"pedidos|facturacion-worker|notificaciones|rastreo"'

def row(title, y):

    panels.append({
        "id": len(panels) + 1,
        "type": "row",
        "title": title,
        "collapsed": False,
        "panels": [],
        "gridPos": {
            "x": 0, "y": y,
            "w": 24, "h": 1
        }
    })

def panel(title, queries, x, y, w, h,
          kind="timeseries", unit="short",
          description="", decimals=2,
          thresholds=None, stepped=False):

    targets = []

    for i, (expr, legend) in enumerate(queries):

        targets.append({
            "refId": chr(65 + i),
            "datasource": DS,
            "expr": expr,
            "legendFormat": legend,
            "instant": kind == "stat",
            "range": kind != "stat",
            "editorMode": "code"
        })

    defaults = {
        "unit": unit,
        "decimals": decimals,
        "color": {
            "mode": "thresholds" if kind == "stat"
            else "palette-classic"
        },
        "thresholds": {
            "mode": "absolute",
            "steps": thresholds or [
                {"color": "green", "value": None}
            ]
        }
    }

    if unit == "percent":
        defaults["min"] = 0
        defaults["max"] = 100

    options = {}

    if kind == "timeseries":

        defaults["custom"] = {
            "drawStyle": "line",
            "lineInterpolation": "stepAfter"
                if stepped else "linear",
            "lineWidth": 2,
            "fillOpacity": 12,
            "showPoints": "never",
            "spanNulls": False
        }

        options = {
            "legend": {
                "displayMode": "list",
                "placement": "bottom",
                "showLegend": True
            },
            "tooltip": {"mode": "multi"}
        }

    elif kind == "stat":

        options = {
            "colorMode": "value",
            "graphMode": "none",
            "justifyMode": "center",
            "reduceOptions": {
                "calcs": ["lastNotNull"],
                "fields": "",
                "values": False
            }
        }

    panels.append({
        "id": len(panels) + 1,
        "title": title,
        "description": description,
        "type": kind,
        "datasource": DS,
        "gridPos": {
            "x": x, "y": y,
            "w": w, "h": h
        },
        "targets": targets,
        "fieldConfig": {
            "defaults": defaults,
            "overrides": []
        },
        "options": options
    })

# BLOQUE 1: DISPONIBILIDAD

row("01 | Disponibilidad general", 0)

panel(
    "Targets UP - Istio",
    [('sum(up{job="monitoring/istio-envoy"})', "UP")],
    0, 1, 6, 5, "stat", decimals=0
)

panel(
    "Targets UP - RabbitMQ",
    [('sum(up{namespace="logiandes",service="logiandes-rabbitmq"})', "UP")],
    6, 1, 6, 5, "stat", decimals=0
)

panel(
    "Mensajes DLQ",
    [('sum(max by (queue,vhost) (rabbitmq_detailed_queue_messages{namespace="logiandes",vhost="logiandes",queue=~".*[.]dlq"}))', "DLQ")],
    12, 1, 6, 5, "stat", decimals=0,
    thresholds=[
        {"color": "green", "value": None},
        {"color": "red", "value": 1}
    ]
)

panel(
    "Replicas disponibles",
    [(f'sum(kube_deployment_status_replicas_available{{{DEP}}})', "Replicas")],
    18, 1, 6, 5, "stat", decimals=0
)

# BLOQUE 2: ISTIO Y HTTP

row("02 | Rendimiento HTTP e Istio", 6)

panel(
    "Solicitudes por segundo - Pedidos",
    [(f'sum(rate(istio_requests_total{{{HTTP}}}[2m]))', "RPS")],
    0, 7, 12, 8, unit="reqps"
)

panel(
    "Porcentaje de respuestas HTTP 2xx",
    [(
        f'100 * (sum(rate(istio_requests_total{{{HTTP},response_code=~"2.."}}[5m])) or 0 * sum(rate(istio_requests_total{{{HTTP}}}[5m])))'
        f' / sum(rate(istio_requests_total{{{HTTP}}}[5m]))',
        "Exito HTTP"
    )],
    12, 7, 12, 8, unit="percent",
    description="Sin trafico, la tasa de exito no es calculable."
)

panel(
    "Latencia P50 / P95 / P99",
    [
        (
            f'histogram_quantile({q}, sum by (le) '
            f'(rate(istio_request_duration_milliseconds_bucket{{{HTTP}}}[5m])))',
            name
        )
        for q, name in [
            (0.50, "P50"),
            (0.95, "P95"),
            (0.99, "P99")
        ]
    ],
    0, 15, 12, 8, unit="ms"
)

panel(
    "Respuestas HTTP por codigo",
    [(
        f'sum by (response_code) (rate(istio_requests_total{{{HTTP}}}[2m]))',
        "{{response_code}}"
    )],
    12, 15, 12, 8, unit="reqps"
)

panel(
    "Errores HTTP 4xx y 5xx",
    [
        (
            f'sum(rate(istio_requests_total{{{HTTP},response_code=~"4.."}}[5m])) or 0 * sum(rate(istio_requests_total{{{HTTP}}}[5m]))',
            "4xx"
        ),
        (
            f'sum(rate(istio_requests_total{{{HTTP},response_code=~"5.."}}[5m])) or 0 * sum(rate(istio_requests_total{{{HTTP}}}[5m]))',
            "5xx"
        )
    ],
    0, 23, 12, 8, unit="reqps"
)

panel(
    "Solicitudes por pod de Pedidos",
    [(
        f'sum by (pod) (rate(istio_requests_total{{{HTTP}}}[2m]))',
        "{{pod}}"
    )],
    12, 23, 12, 8, unit="reqps"
)

# BLOQUE 3: RECURSOS

row("03 | Infraestructura y recursos", 31)

panel(
    "CPU por contenedor",
    [(
        '1000 * sum by (container) '
        '(rate(container_cpu_usage_seconds_total'
        '{namespace="logiandes",container!="",container!="POD"}[5m]))',
        "{{container}}"
    )],
    0, 32, 12, 9, unit="short",
    description="Consumo de CPU expresado en millicores."
)

panel(
    "Memoria por contenedor",
    [(
        'sum by (container) '
        '(container_memory_working_set_bytes'
        '{namespace="logiandes",container!="",container!="POD"})',
        "{{container}}"
    )],
    12, 32, 12, 9, unit="bytes"
)

# BLOQUE 4: RABBITMQ

row("04 | Mensajeria RabbitMQ", 41)

panel(
    "Mensajes pendientes - colas de negocio",
    [(
        f'max by (queue) (rabbitmq_detailed_queue_messages_ready'
        f'{{{RMQ},queue=~".*[.]q"}})',
        "{{queue}}"
    )],
    0, 42, 12, 9, decimals=0
)

panel(
    "Mensajes sin confirmar",
    [(
        f'max by (queue) (rabbitmq_detailed_queue_messages_unacked'
        f'{{{RMQ},queue=~".*[.]q"}})',
        "{{queue}}"
    )],
    12, 42, 12, 9, decimals=0
)

panel(
    "Mensajes en colas Retry",
    [(
        f'max by (queue) (rabbitmq_detailed_queue_messages'
        f'{{{RMQ},queue=~".*[.]retry[.].*"}})',
        "{{queue}}"
    )],
    0, 51, 12, 9, decimals=0
)

panel(
    "Mensajes en Dead Letter Queues",
    [(
        f'max by (queue) (rabbitmq_detailed_queue_messages'
        f'{{{RMQ},queue=~".*[.]dlq"}})',
        "{{queue}}"
    )],
    12, 51, 12, 9, decimals=0
)

panel(
    "Consumidores activos por cola",
    [(
        f'max by (queue) (rabbitmq_detailed_queue_consumers'
        f'{{{RMQ},queue=~".*[.]q"}})',
        "{{queue}}"
    )],
    0, 60, 24, 8, decimals=0,
    stepped=True
)

# BLOQUE 5: ESCALABILIDAD

row("05 | Escalamiento HPA y KEDA", 68)

panel(
    "Replicas disponibles HPA y KEDA",
    [(
        f'kube_deployment_status_replicas_available{{{WORKERS}}}',
        "{{deployment}}"
    )],
    0, 69, 24, 10,
    decimals=0, stepped=True
)

panel(
    "HPA - Replicas actuales",
    [(
        f'kube_horizontalpodautoscaler_status_current_replicas{{{HPA}}}',
        "{{horizontalpodautoscaler}}"
    )],
    0, 79, 12, 8,
    decimals=0, stepped=True
)

panel(
    "HPA - Replicas deseadas",
    [(
        f'kube_horizontalpodautoscaler_status_desired_replicas{{{HPA}}}',
        "{{horizontalpodautoscaler}}"
    )],
    12, 79, 12, 8,
    decimals=0, stepped=True
)

panel(
    "Disponibilidad targets Istio",
    [('up{job="monitoring/istio-envoy"}', "{{pod}}")],
    0, 87, 12, 8,
    decimals=0, stepped=True
)

panel(
    "Disponibilidad targets RabbitMQ",
    [('up{namespace="logiandes",service="logiandes-rabbitmq"}', "{{pod}}")],
    12, 87, 12, 8,
    decimals=0, stepped=True
)

dashboard = {
    "id": None,
    "uid": "logiandes-proyecto-final",
    "title": "LogiAndes | Observabilidad Integral",
    "description": "Proyecto Final - Kubernetes, Istio, RabbitMQ, HPA y KEDA",
    "tags": [
        "logiandes",
        "proyecto-final",
        "observabilidad",
        "kubernetes"
    ],
    "schemaVersion": 39,
    "version": 1,
    "editable": True,
    "refresh": "15s",
    "timezone": "browser",
    "time": {"from": "now-3h", "to": "now"},
    "panels": panels,
    "templating": {"list": []},
    "annotations": {"list": []}
}

output = Path(__file__).parent / "logiandes-dashboard.json"

output.write_text(
    json.dumps(dashboard, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

print("DASHBOARD:", output)
print("DATASOURCE UID:", UID)
print("PANELES:", sum(p["type"] != "row" for p in panels))
print("SECCIONES:", sum(p["type"] == "row" for p in panels))
