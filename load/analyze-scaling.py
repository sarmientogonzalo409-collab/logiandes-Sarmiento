import csv
import json

from pathlib import Path
from collections import defaultdict
from statistics import mean

ROOT = Path("evidencias/tarea7")

groups = defaultdict(list)

with (ROOT / "E729-metricas-prometheus-15s.csv").open() as f:
    for row in csv.DictReader(f):

        labels = json.loads(row["etiquetas"])
        metric = row["metrica"]

        if metric == "replicas":
            name = labels.get("deployment")

        elif metric in ("colas", "consumidores"):
            name = labels.get("queue")

        elif metric == "cpu-pedidos":
            name = labels.get("pod")

        else:
            continue

        groups[
            (row["perfil"], metric, name)
        ].append(
            (row["timestamp"], float(row["valor"]))
        )

profiles = [
    "ramp",
    "spike",
    "sustained",
    "sustained-optimized"
]

print("=== ANALISIS DE AUTOESCALADO TAREA 7 ===")

for profile in profiles:

    print("\n" + "=" * 60)
    print("PERFIL:", profile)
    print("=" * 60)

    for metric in [
        "replicas",
        "colas",
        "consumidores",
        "cpu-pedidos"
    ]:

        print("\n---", metric.upper(), "---")

        for (p, m, name), samples in sorted(groups.items()):

            if p != profile or m != metric:
                continue

            samples.sort()
            values = [v for _, v in samples]

            print("\nCOMPONENTE:", name)
            print("MUESTRAS:", len(values))
            print("INICIAL:", values[0])
            print("MINIMO:", min(values))
            print("MAXIMO:", max(values))
            print("PROMEDIO:", round(mean(values), 2))
            print("FINAL:", values[-1])

            if metric == "replicas":

                up = sum(
                    b > a for a, b
                    in zip(values, values[1:])
                )

                down = sum(
                    b < a for a, b
                    in zip(values, values[1:])
                )

                print("ESCALADOS ASCENDENTES:", up)
                print("ESCALADOS DESCENDENTES:", down)
                print("CAMBIOS TOTALES:", up + down)

                print("TRANSICIONES:")

                for i in range(1, len(samples)):
                    if values[i] != values[i-1]:
                        print(
                            samples[i][0],
                            values[i-1],
                            "->",
                            values[i]
                        )
