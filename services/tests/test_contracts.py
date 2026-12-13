import json
from pathlib import Path
from collections import Counter

from jsonschema import Draft202012Validator
from jsonschema import FormatChecker

from services.common.db import get_connection

root = Path(__file__).resolve().parents[2]

schemas = root / "services/schemas/v1"

validators = {}

for path in sorted(schemas.glob("*.json")):

    schema = json.loads(path.read_text())

    Draft202012Validator.check_schema(schema)

    validators[path.stem] = Draft202012Validator(
        schema,
        format_checker=FormatChecker()
    )

valid = Counter()
invalid = Counter()

with get_connection() as conn:

    with conn.cursor(name="validate_contracts") as cur:

        cur.execute("""
            SELECT routing_key, message_id, payload
            FROM tarea5.outbox
            ORDER BY routing_key
        """)

        for routing_key, message_id, payload in cur:

            try:

                validators[routing_key].validate(payload)

                valid[routing_key] += 1

            except Exception as exc:

                invalid[routing_key] += 1

                if invalid[routing_key] <= 3:

                    print(
                        "ERROR:",
                        routing_key,
                        message_id,
                        str(exc)
                    )

print("\n===== VALIDACION DE CONTRATOS =====")

for name in sorted(validators):

    print(
        name,
        "VALIDOS:", valid[name],
        "INVALIDOS:", invalid[name]
    )

print("\nCONTRATOS:", len(validators))
print("MENSAJES VALIDOS:", sum(valid.values()))
print("MENSAJES INVALIDOS:", sum(invalid.values()))

if invalid:
    raise SystemExit(1)

print("VALIDACION EXITOSA")
