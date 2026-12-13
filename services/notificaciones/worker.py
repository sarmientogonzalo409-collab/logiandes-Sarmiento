from services.common.consumer import run_consumer

TIPOS = {
    "pedido.confirmado.v1": "CONFIRMACION",
    "pedido.cancelado.v1": "CANCELACION"
}


def handler(cur, message):

    tipo = TIPOS[message["type"]]

    cur.execute("""
        INSERT INTO tarea5.notificaciones (
            pedido_id,
            message_id,
            tipo
        )
        VALUES (%s, %s, %s)
    """, (
        message["pedido_id"],
        message["message_id"],
        tipo
    ))


if __name__ == "__main__":
    run_consumer("notificaciones", handler)
