from services.common.consumer import run_consumer
from services.common.messages import add_outbox


def handler(cur, message):

    pedido_id = message["pedido_id"]
    tipo = message["type"]

    cur.execute("""
        SELECT simular_fallo
        FROM tarea5.pedidos
        WHERE id = %s
    """, (pedido_id,))

    row = cur.fetchone()

    if row is None:
        raise ValueError("Pedido no encontrado")

    fallo = row[0]

    if tipo == "vehiculo.asignar.v1":

        if fallo == "SIN_VEHICULO":

            add_outbox(
                cur,
                pedido_id,
                "vehiculo.no_disponible.v1",
                "despacho",
                {"motivo": "No existen vehiculos disponibles"}
            )

            return

        vehiculo = "VH-" + pedido_id[:8].upper()

        cur.execute("""
            INSERT INTO tarea5.vehiculos (
                pedido_id, vehiculo, estado
            )
            VALUES (%s, %s, 'ASIGNADO')
            ON CONFLICT (pedido_id) DO NOTHING
        """, (pedido_id, vehiculo))

        add_outbox(
            cur,
            pedido_id,
            "vehiculo.asignado.v1",
            "despacho",
            {"vehiculo": vehiculo}
        )

    elif tipo == "vehiculo.liberar.v1":

        cur.execute("""
            UPDATE tarea5.vehiculos
            SET estado = 'LIBERADO',
                actualizado_en = now()
            WHERE pedido_id = %s
              AND estado = 'ASIGNADO'
        """, (pedido_id,))

        cur.execute("""
            INSERT INTO tarea5.compensaciones (
                pedido_id, accion, message_id
            )
            VALUES (%s, 'LIBERAR_VEHICULO', %s)
            ON CONFLICT (pedido_id, accion) DO NOTHING
        """, (
            pedido_id,
            message["message_id"]
        ))

        add_outbox(
            cur,
            pedido_id,
            "vehiculo.liberado.v1",
            "despacho",
            {}
        )

    else:
        raise ValueError("Comando no soportado")


if __name__ == "__main__":
    run_consumer("despacho", handler)
