from services.common.consumer import run_consumer
from services.common.messages import add_outbox


def command(cur, pedido_id, tipo, data=None):

    return add_outbox(
        cur,
        pedido_id,
        tipo,
        "orquestador",
        data or {},
        exchange="logiandes.commands"
    )


def change_state(cur, pedido_id, estado, motivo=None):

    cur.execute("""
        UPDATE tarea5.saga_state
        SET estado = %s,
            motivo = COALESCE(%s, motivo),
            actualizado_en = now()
        WHERE pedido_id = %s
    """, (estado, motivo, pedido_id))


def finish(cur, pedido_id, estado, motivo=None):

    cur.execute("""
        UPDATE tarea5.pedidos
        SET estado = %s,
            actualizado_en = now()
        WHERE id = %s
    """, (estado, pedido_id))

    cur.execute("""
        UPDATE tarea5.saga_state
        SET estado = %s,
            motivo = COALESCE(%s, motivo),
            actualizado_en = now(),
            finalizado_en = now()
        WHERE pedido_id = %s
    """, (estado, motivo, pedido_id))

    tipo = (
        "pedido.confirmado.v1"
        if estado == "CONFIRMADO"
        else "pedido.cancelado.v1"
    )

    add_outbox(
        cur,
        pedido_id,
        tipo,
        "orquestador",
        {"estado": estado, "motivo": motivo}
    )


def handler(cur, message):

    pedido_id = message["pedido_id"]
    tipo = message["type"]
    data = message["data"]

    if tipo == "pedido.creado.v1":

        cur.execute("""
            INSERT INTO tarea5.saga_state (
                pedido_id, estado
            )
            VALUES (%s, 'ESPERANDO_CREDITO')
            ON CONFLICT (pedido_id) DO NOTHING
            RETURNING pedido_id
        """, (pedido_id,))

        if cur.fetchone() is not None:
            command(
                cur,
                pedido_id,
                "credito.reservar.v1",
                {"monto": data["monto"]}
            )

        return

    cur.execute("""
        SELECT estado, motivo
        FROM tarea5.saga_state
        WHERE pedido_id = %s
        FOR UPDATE
    """, (pedido_id,))

    row = cur.fetchone()

    if row is None:
        raise ValueError("SAGA no encontrada")

    estado, motivo = row

    if estado in ("CONFIRMADO", "CANCELADO"):
        return

    if (
        tipo == "credito.reservado.v1"
        and estado == "ESPERANDO_CREDITO"
    ):

        change_state(
            cur, pedido_id, "ESPERANDO_VEHICULO"
        )

        command(
            cur, pedido_id, "vehiculo.asignar.v1"
        )

    elif (
        tipo == "credito.rechazado.v1"
        and estado == "ESPERANDO_CREDITO"
    ):

        finish(
            cur,
            pedido_id,
            "CANCELADO",
            "SIN_CREDITO"
        )

    elif (
        tipo == "vehiculo.no_disponible.v1"
        and estado == "ESPERANDO_VEHICULO"
    ):

        change_state(
            cur,
            pedido_id,
            "COMPENSANDO_CREDITO",
            "SIN_VEHICULO"
        )

        command(
            cur, pedido_id, "credito.liberar.v1"
        )

    elif (
        tipo == "vehiculo.asignado.v1"
        and estado == "ESPERANDO_VEHICULO"
    ):

        cur.execute("""
            SELECT simular_fallo
            FROM tarea5.pedidos
            WHERE id = %s
        """, (pedido_id,))

        fallo = cur.fetchone()[0]

        if fallo == "FALLO_CONFIRMACION":

            change_state(
                cur,
                pedido_id,
                "COMPENSANDO_VEHICULO",
                "FALLO_CONFIRMACION"
            )

            command(
                cur,
                pedido_id,
                "vehiculo.liberar.v1"
            )

        else:

            finish(
                cur, pedido_id, "CONFIRMADO"
            )

    elif (
        tipo == "vehiculo.liberado.v1"
        and estado == "COMPENSANDO_VEHICULO"
    ):

        change_state(
            cur,
            pedido_id,
            "COMPENSANDO_CREDITO"
        )

        command(
            cur, pedido_id, "credito.liberar.v1"
        )

    elif (
        tipo == "credito.liberado.v1"
        and estado == "COMPENSANDO_CREDITO"
    ):

        finish(
            cur,
            pedido_id,
            "CANCELADO",
            motivo
        )

    else:

        raise ValueError(
            f"Transicion no permitida: {estado} -> {tipo}"
        )


if __name__ == "__main__":
    run_consumer("orquestador", handler)
