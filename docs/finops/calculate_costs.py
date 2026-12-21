import csv
from pathlib import Path

CPU_RATE = 0.04
RAM_RATE = 0.005
FIXED_COST = 0.50
MONTH_HOURS = 730

scenarios = [
    ("Minimo", 10, 1.575, 1472, 5),
    ("Medio", 12, 1.725, 1600, 10),
    ("Pico", 16, 2.200, 1888, 15),
]

rows = []

print("===== MODELO FINOPS LOGIANDES =====")
print("MODELO REFERENCIAL, NO FACTURACION REAL")
print("USD VCPU/H:", CPU_RATE)
print("USD GIB/H:", RAM_RATE)
print("COSTO FIJO/H SUPUESTO:", FIXED_COST)

for name, replicas, cpu, ram, rps in scenarios:

    app_cost = cpu * CPU_RATE + ram / 1024 * RAM_RATE
    hourly = app_cost + FIXED_COST
    monthly = hourly * MONTH_HOURS
    cost_1000 = hourly * 1000 / (rps * 3600)

    print("\nESCENARIO:", name)
    print("REPLICAS:", replicas)
    print("VCPU:", cpu)
    print("RAM MIB:", ram)
    print("PEDIDOS/S SUPUESTOS:", rps)
    print("COSTO APLICACIONES/H:", round(app_cost, 5))
    print("COSTO TOTAL ESTIMADO/H:", round(hourly, 5))
    print("COSTO MENSUAL:", round(monthly, 2))
    print("COSTO POR 1000 PEDIDOS:", round(cost_1000, 5))

    rows.append([
        name, replicas, cpu, ram, rps,
        round(app_cost, 5),
        round(hourly, 5),
        round(monthly, 2),
        round(cost_1000, 5)
    ])

path = Path("docs/finops/escenarios-costos.csv")

with path.open("w", newline="") as f:

    writer = csv.writer(f)

    writer.writerow([
        "escenario", "replicas", "vcpu",
        "ram_mib", "pedidos_segundo_supuesto",
        "usd_aplicaciones_hora",
        "usd_total_hora",
        "usd_mes", "usd_1000_pedidos"
    ])

    writer.writerows(rows)

print("\nARCHIVO GENERADO:", path)
