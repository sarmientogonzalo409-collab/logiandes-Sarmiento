from services.common.consumer import run_consumer


def handler(cur, message):

    if message["type"] != "pedido.confirmado.v1":
        raise ValueError("Evento no soportado")

    cur.execute("""
        INSERT INTO tarea5.facturas (
            pedido_id,
            monto,
            message_id
        )
        SELECT id, monto, %s
        FROM tarea5.pedidos
        WHERE id = %s
    """, (
        message["message_id"],
        message["pedido_id"]
    ))

    if cur.rowcount != 1:
        raise ValueError("Pedido no encontrado")


if __name__ == "__main__":
    run_consumer("facturacion", handler)
