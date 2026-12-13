from datetime import datetime
from services.common.db import get_connection

prefix = "T5-LOAD-20261213090123-%"

expected = {
    "pedidos": 15000,
    "saga_state": 15000,
    "creditos": 14250,
    "vehiculos": 13500,
    "rastreo": 30000,
    "facturas": 12750,
    "notificaciones": 15000,
    "compensaciones": 2250,
    "outbox": 93000,
    "inbox": 135750
}

errors = []

def check(name, actual, expected):

    correct = actual == expected

    print(
        f"{name}: "
        f"esperado={expected} "
        f"actual={actual} "
        f"resultado={'OK' if correct else 'ERROR'}"
    )

    if not correct:
        errors.append(name)


print("FECHA:", datetime.now().astimezone())
print("PREFIJO:", prefix)

with get_connection() as conn:
    with conn.cursor() as cur:

        cur.execute("""
            SET TRANSACTION ISOLATION LEVEL REPEATABLE READ
            READ ONLY
        """)

        print("\n===== CONCILIACION DE TABLAS =====")

        for tabla, esperado in expected.items():

            if tabla == "pedidos":

                cur.execute("""
                    SELECT count(*)
                    FROM tarea5.pedidos
                    WHERE referencia LIKE %s
                """, (prefix,))

            else:

                cur.execute(f"""
                    SELECT count(*)
                    FROM tarea5.{tabla} t
                    JOIN tarea5.pedidos p
                        ON p.id = t.pedido_id
                    WHERE p.referencia LIKE %s
                """, (prefix,))

            check(tabla.upper(), cur.fetchone()[0], esperado)

        print("\n===== ESTADOS FINALES =====")

        for estado, esperado in [
            ("CONFIRMADO", 12750),
            ("CANCELADO", 2250),
            ("PENDIENTE", 0)
        ]:

            cur.execute("""
                SELECT count(*)
                FROM tarea5.pedidos
                WHERE referencia LIKE %s
                  AND estado = %s
            """, (prefix, estado))

            check(estado, cur.fetchone()[0], esperado)

        print("\n===== CONSISTENCIA DE ESCENARIOS =====")

        cur.execute("""
            SELECT count(*)
            FROM tarea5.pedidos
            WHERE referencia LIKE %s
              AND estado IS DISTINCT FROM
                  CASE WHEN simular_fallo IS NULL
                       THEN 'CONFIRMADO'
                       ELSE 'CANCELADO'
                  END
        """, (prefix,))

        check("ESTADOS INCORRECTOS", cur.fetchone()[0], 0)

        print("\n===== OUTBOX =====")

        cur.execute("""
            SELECT count(*)
            FROM tarea5.outbox o
            JOIN tarea5.pedidos p ON p.id = o.pedido_id
            WHERE p.referencia LIKE %s
              AND o.publicado_en IS NULL
        """, (prefix,))

        check("OUTBOX PENDIENTES", cur.fetchone()[0], 0)

        cur.execute("""
            WITH eventos AS (
                SELECT pedido_id, count(*) AS cantidad
                FROM tarea5.outbox
                WHERE routing_key = 'pedido.creado.v1'
                  AND publicado_en IS NOT NULL
                GROUP BY pedido_id
            )
            SELECT count(*)
            FROM tarea5.pedidos p
            LEFT JOIN eventos e ON e.pedido_id = p.id
            WHERE p.referencia LIKE %s
              AND COALESCE(e.cantidad, 0) <> 1
        """, (prefix,))

        check("PEDIDOS SIN EVENTO UNICO", cur.fetchone()[0], 0)

        print("\n===== CONSISTENCIA SAGA =====")

        cur.execute("""
            SELECT count(*)
            FROM tarea5.pedidos p
            LEFT JOIN tarea5.saga_state s
                ON s.pedido_id = p.id
            WHERE p.referencia LIKE %s
              AND (
                  s.estado IS DISTINCT FROM p.estado
                  OR s.finalizado_en IS NULL
                  OR s.motivo IS DISTINCT FROM p.simular_fallo
              )
        """, (prefix,))

        check("INCONSISTENCIAS SAGA", cur.fetchone()[0], 0)

        print("\n===== COMPENSACIONES =====")

        for accion, esperado in [
            ("LIBERAR_CREDITO", 1500),
            ("LIBERAR_VEHICULO", 750)
        ]:

            cur.execute("""
                SELECT count(*)
                FROM tarea5.compensaciones c
                JOIN tarea5.pedidos p ON p.id = c.pedido_id
                WHERE p.referencia LIKE %s
                  AND c.accion = %s
            """, (prefix, accion))

            check(accion, cur.fetchone()[0], esperado)

        print("\n===== RECURSOS NO COMPENSADOS =====")

        cur.execute("""
            SELECT count(*)
            FROM tarea5.creditos c
            JOIN tarea5.pedidos p ON p.id = c.pedido_id
            WHERE p.referencia LIKE %s
              AND p.estado = 'CANCELADO'
              AND c.estado = 'RESERVADO'
        """, (prefix,))

        check("CREDITOS SIN LIBERAR", cur.fetchone()[0], 0)

        cur.execute("""
            SELECT count(*)
            FROM tarea5.vehiculos v
            JOIN tarea5.pedidos p ON p.id = v.pedido_id
            WHERE p.referencia LIKE %s
              AND p.estado = 'CANCELADO'
              AND v.estado = 'ASIGNADO'
        """, (prefix,))

        check("VEHICULOS SIN LIBERAR", cur.fetchone()[0], 0)

        print("\n===== FACTURACION =====")

        cur.execute("""
            SELECT count(*)
            FROM tarea5.facturas f
            JOIN tarea5.pedidos p ON p.id = f.pedido_id
            WHERE p.referencia LIKE %s
              AND p.estado <> 'CONFIRMADO'
        """, (prefix,))

        check("FACTURAS INCORRECTAS", cur.fetchone()[0], 0)

        print("\n===== IDEMPOTENCIA =====")

        for tabla, campos in [
            ("inbox", "t.consumidor, t.message_id"),
            ("facturas", "t.pedido_id"),
            ("rastreo", "t.message_id"),
            ("notificaciones", "t.pedido_id, t.tipo"),
            ("compensaciones", "t.pedido_id, t.accion")
        ]:

            cur.execute(f"""
                SELECT count(*) FROM (
                    SELECT {campos}
                    FROM tarea5.{tabla} t
                    JOIN tarea5.pedidos p ON p.id = t.pedido_id
                    WHERE p.referencia LIKE %s
                    GROUP BY {campos}
                    HAVING count(*) > 1
                ) duplicados
            """, (prefix,))

            check(
                f"DUPLICADOS {tabla.upper()}",
                cur.fetchone()[0],
                0
            )

        print("\n===== CONCILIACION DE ENTREGAS =====")

        cur.execute("""
            WITH rutas(tipo, consumidor) AS (
                VALUES
                ('pedido.creado.v1', 'rastreo'),
                ('pedido.creado.v1', 'orquestador'),
                ('pedido.confirmado.v1', 'rastreo'),
                ('pedido.confirmado.v1', 'facturacion'),
                ('pedido.confirmado.v1', 'notificaciones'),
                ('pedido.cancelado.v1', 'rastreo'),
                ('pedido.cancelado.v1', 'notificaciones'),
                ('credito.reservar.v1', 'credito'),
                ('credito.reservado.v1', 'orquestador'),
                ('credito.rechazado.v1', 'orquestador'),
                ('credito.liberar.v1', 'credito'),
                ('credito.liberado.v1', 'orquestador'),
                ('vehiculo.asignar.v1', 'despacho'),
                ('vehiculo.asignado.v1', 'orquestador'),
                ('vehiculo.no_disponible.v1', 'orquestador'),
                ('vehiculo.liberar.v1', 'despacho'),
                ('vehiculo.liberado.v1', 'orquestador')
            ),
            esperados AS (
                SELECT o.message_id, r.consumidor
                FROM tarea5.outbox o
                JOIN tarea5.pedidos p ON p.id = o.pedido_id
                JOIN rutas r ON r.tipo = o.routing_key
                WHERE p.referencia LIKE %s
            ),
            recibidos AS (
                SELECT i.message_id, i.consumidor
                FROM tarea5.inbox i
                JOIN tarea5.pedidos p ON p.id = i.pedido_id
                WHERE p.referencia LIKE %s
            )
            SELECT
                (SELECT count(*) FROM esperados),
                (SELECT count(*) FROM recibidos),
                (SELECT count(*) FROM (
                    SELECT * FROM esperados
                    EXCEPT
                    SELECT * FROM recibidos
                ) faltantes),
                (SELECT count(*) FROM (
                    SELECT * FROM recibidos
                    EXCEPT
                    SELECT * FROM esperados
                ) adicionales)
        """, (prefix, prefix))

        enviados, recibidos, faltantes, adicionales = cur.fetchone()

        check("ENTREGAS ESPERADAS", enviados, 135750)
        check("ENTREGAS PROCESADAS", recibidos, 135750)
        check("ENTREGAS FALTANTES", faltantes, 0)
        check("ENTREGAS INESPERADAS", adicionales, 0)

        print("\n===== INTEGRIDAD TAREA 3 =====")

        cur.execute("SELECT count(*) FROM public.pedidos_conf")

        check("REGISTROS TAREA 3", cur.fetchone()[0], 2681)

print("\n===== RESULTADO FINAL =====")
print("ERRORES:", len(errors))

if errors:
    print("CONCILIACION CON DIFERENCIAS:", errors)
    raise SystemExit(1)

print("CONCILIACION DEFINITIVA EXITOSA")
