from services.common.consumer import run_consumer

ESTADOS = {
    "pedido.creado.v1": "PENDIENTE",
    "pedido.confirmado.v1": "CONFIRMADO",
    "pedido.cancelado.v1": "CANCELADO"
}


def handler(cur, message):

    estado = ESTADOS[message["type"]]

    cur.execute("""
        INSERT INTO tarea5.rastreo (
            pedido_id,
            message_id,
            estado
        )
        VALUES (%s, %s, %s)
    """, (
        message["pedido_id"],
        message["message_id"],
        estado
    ))


if __name__ == "__main__":
    run_consumer("rastreo", handler)
