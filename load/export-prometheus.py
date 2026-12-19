import csv
import json
import urllib.parse
import urllib.request

from pathlib import Path
from datetime import datetime

BASE = "http://localhost:9090"
OUTPUT = Path("evidencias/tarea7")
OUTPUT.mkdir(parents=True, exist_ok=True)

profiles = {
    "ramp": (
        "2026-12-19T00:40:12-05:00",
        "2026-12-19T00:56:30-05:00"
    ),
    "spike": (
        "2026-12-19T10:26:35-05:00",
        "2026-12-19T10:38:00-05:00"
    ),
    "sustained": (
        "2026-12-19T10:38:12-05:00",
        "2026-12-19T11:05:26-05:00"
    ),
    "sustained-optimized": (
        "2026-12-19T11:21:33-05:00",
        "2026-12-19T11:48:39-05:00"
    )
}

queries = {
    "replicas": '''
        kube_deployment_status_replicas_available{
            namespace="logiandes",
            deployment=~"pedidos|facturacion-worker|notificaciones|rastreo"
        }
    ''',

    "cpu-pedidos": '''
        sum by(pod)(
            rate(container_cpu_usage_seconds_total{
                namespace="logiandes",
                container="pedidos"
            }[1m])
        ) * 1000
    ''',

    "cpu-servicios": '''
        sum by(pod,container)(
            rate(container_cpu_usage_seconds_total{
                namespace="logiandes",
                container!="",
                container!="POD"
            }[1m])
        ) * 1000
    ''',

    "rps-pedidos": '''
        sum by(pod)(
            rate(istio_requests_total{
                namespace="logiandes",
                destination_workload="pedidos",
                reporter="destination"
            }[2m])
        )
    ''',

    "colas": '''
        max by(queue)(
            rabbitmq_detailed_queue_messages{
                vhost="logiandes",
                queue=~"facturacion.q|notificaciones.q|rastreo.q"
            }
        )
    ''',

    "consumidores": '''
        max by(queue)(
            rabbitmq_detailed_queue_consumers{
                vhost="logiandes",
                queue=~"facturacion.q|notificaciones.q|rastreo.q"
            }
        )
    '''
}

rows = []
report = []

for profile, (start, end) in profiles.items():

    print("\nPERFIL:", profile)

    for metric, query in queries.items():

        params = urllib.parse.urlencode({
            "query": query,
            "start": datetime.fromisoformat(start).timestamp(),
            "end": datetime.fromisoformat(end).timestamp(),
            "step": "15s"
        })

        url = f"{BASE}/api/v1/query_range?{params}"

        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                result = json.load(response)

            if result.get("status") != "success":
                raise RuntimeError(result.get("error"))

            series = result["data"]["result"]
            samples = 0

            for item in series:
                labels = item["metric"]

                for timestamp, value in item["values"]:

                    rows.append([
                        profile,
                        metric,
                        datetime.fromtimestamp(
                            timestamp
                        ).astimezone().isoformat(),
                        json.dumps(labels, sort_keys=True),
                        value
                    ])

                    samples += 1

            message = (
                f"{metric}: {len(series)} series, "
                f"{samples} muestras"
            )

            if not samples:
                message += " - SIN DATOS"

        except Exception as exc:
            message = f"{metric}: ERROR - {exc}"

        print(message)
        report.append(f"{profile} | {message}")

csv_path = OUTPUT / "E729-metricas-prometheus-15s.csv"

with csv_path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)

    writer.writerow([
        "perfil",
        "metrica",
        "timestamp",
        "etiquetas",
        "valor"
    ])

    writer.writerows(rows)

report.append(f"\nTOTAL MUESTRAS EXPORTADAS: {len(rows)}")

(OUTPUT / "E729-resumen-exportacion.txt").write_text(
    "\n".join(report) + "\n",
    encoding="utf-8"
)

print("\nTOTAL MUESTRAS EXPORTADAS:", len(rows))
print("ARCHIVO:", csv_path)
