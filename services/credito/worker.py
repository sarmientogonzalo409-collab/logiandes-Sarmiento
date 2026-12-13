from services.common.consumer import run_consumer
from services.common.messages import add_outbox


def handler(cur, message):

    pedido_id = message["pedido_id"]
    tipo = message["type"]

    cur.execute("""
        SELECT monto, simular_fallo
        FROM tarea5.pedidos
        WHERE id = %s
    """, (pedido_id,))

    row = cur.fetchone()

    if row is None:
        raise ValueError("Pedido no encontrado")

    monto, fallo = row

    if tipo == "credito.reservar.v1":

        if fallo == "SIN_CREDITO":

            add_outbox(
                cur,
                pedido_id,
                "credito.rechazado.v1",
                "credito",
                {"motivo": "Credito insuficiente"}
            )

            return

        cur.execute("""
            INSERT INTO tarea5.creditos (
                pedido_id, monto, estado
            )
            VALUES (%s, %s, 'RESERVADO')
            ON CONFLICT (pedido_id) DO NOTHING
        """, (pedido_id, monto))

        add_outbox(
            cur,
            pedido_id,
            "credito.reservado.v1",
            "credito",
            {"monto": str(monto)}
        )

    elif tipo == "credito.liberar.v1":

        cur.execute("""
            UPDATE tarea5.creditos
            SET estado = 'LIBERADO',
                actualizado_en = now()
            WHERE pedido_id = %s
              AND estado = 'RESERVADO'
        """, (pedido_id,))

        cur.execute("""
            INSERT INTO tarea5.compensaciones (
                pedido_id, accion, message_id
            )
            VALUES (%s, 'LIBERAR_CREDITO', %s)
            ON CONFLICT (pedido_id, accion) DO NOTHING
        """, (
            pedido_id,
            message["message_id"]
        ))

        add_outbox(
            cur,
            pedido_id,
            "credito.liberado.v1",
            "credito",
            {"monto": str(monto)}
        )

    else:
        raise ValueError("Comando no soportado")


if __name__ == "__main__":
    run_consumer("credito", handler)
