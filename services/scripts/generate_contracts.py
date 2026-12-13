import json
import copy

from pathlib import Path

root = Path(__file__).resolve().parents[2]

schemas = root / "services/schemas"

destination = schemas / "v1"

destination.mkdir(parents=True, exist_ok=True)

base = json.loads(
    (schemas / "message-v1.json").read_text()
)

text = {"type": "string"}

amount = {
    "type": "string",
    "pattern": r"^[0-9]+\.[0-9]{2}$"
}

empty = {}

contracts = {

    "pedido.creado.v1": (
        "pedidos",
        {
            "referencia": text,
            "cliente": text,
            "monto": amount,
            "simular_fallo": {
                "enum": [
                    None,
                    "SIN_CREDITO",
                    "SIN_VEHICULO",
                    "FALLO_CONFIRMACION"
                ]
            }
        }
    ),

    "pedido.confirmado.v1": (
        "orquestador",
        {
            "estado": {"const": "CONFIRMADO"},
            "motivo": {"type": "null"}
        }
    ),

    "pedido.cancelado.v1": (
        "orquestador",
        {
            "estado": {"const": "CANCELADO"},
            "motivo": {
                "enum": [
                    "SIN_CREDITO",
                    "SIN_VEHICULO",
                    "FALLO_CONFIRMACION"
                ]
            }
        }
    ),

    "credito.reservar.v1": (
        "orquestador",
        {"monto": amount}
    ),

    "credito.reservado.v1": (
        "credito",
        {"monto": amount}
    ),

    "credito.rechazado.v1": (
        "credito",
        {"motivo": text}
    ),

    "credito.liberar.v1": (
        "orquestador",
        empty
    ),

    "credito.liberado.v1": (
        "credito",
        {"monto": amount}
    ),

    "vehiculo.asignar.v1": (
        "orquestador",
        empty
    ),

    "vehiculo.asignado.v1": (
        "despacho",
        {"vehiculo": text}
    ),

    "vehiculo.no_disponible.v1": (
        "despacho",
        {"motivo": text}
    ),

    "vehiculo.liberar.v1": (
        "orquestador",
        empty
    ),

    "vehiculo.liberado.v1": (
        "despacho",
        empty
    )

}

for name, (source, properties) in contracts.items():

    schema = copy.deepcopy(base)

    schema["title"] = name

    schema["properties"]["type"] = {
        "const": name
    }

    schema["properties"]["source"] = {
        "const": source
    }

    schema["properties"]["data"] = {
        "type": "object",
        "properties": properties,
        "required": list(properties.keys()),
        "additionalProperties": False
    }

    path = destination / f"{name}.json"

    path.write_text(
        json.dumps(
            schema,
            indent=2,
            ensure_ascii=False
        ) + "\n",
        encoding="utf-8"
    )

    print("CONTRATO GENERADO:", path.name)

print("TOTAL CONTRATOS:", len(contracts))
