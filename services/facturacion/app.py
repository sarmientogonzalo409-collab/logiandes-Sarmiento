import uuid

from fastapi import FastAPI, HTTPException
from services.common.db import get_connection

app = FastAPI(
    title="LogiAndes - Servicio de Facturacion",
    version="1.0.0"
)


from services.common.tracing import instrument_http

instrument_http(app, "facturacion-api")


@app.get("/health/live")
def liveness():
    return {"status": "UP"}


@app.get("/health")
def health():

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1")

    return {"status": "UP"}


@app.get("/facturas/{pedido_id}")
def consultar_factura(pedido_id: uuid.UUID):

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT pedido_id, monto
                FROM tarea5.facturas
                WHERE pedido_id = %s
            """, (pedido_id,))

            row = cur.fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Factura no encontrada"
        )

    return {
        "pedido_id": str(row[0]),
        "monto": str(row[1])
    }
