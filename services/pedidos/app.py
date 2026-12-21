import uuid
import requests

from decimal import Decimal
from typing import Literal

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from psycopg.errors import UniqueViolation

from services.common.db import get_connection
from services.common.messages import add_outbox
from services.common.auth import require_roles

app = FastAPI(
    title="LogiAndes - Servicio de Pedidos",
    version="1.0.0"
)


class PedidoRequest(BaseModel):
    referencia: str = Field(min_length=1, max_length=100)
    cliente: str = Field(min_length=1, max_length=100)
    monto: Decimal = Field(
        gt=0, max_digits=12, decimal_places=2
    )
    simular_fallo: Literal[
        "SIN_CREDITO",
        "SIN_VEHICULO",
        "FALLO_CONFIRMACION"
    ] | None = None


from services.common.tracing import instrument_http, get_trace_headers

instrument_http(app, "pedidos")


@app.get("/health/live")
def liveness():
    return {"status": "UP"}


@app.get("/health")
def health():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1")

    return {"status": "UP"}


@app.post(
    "/pedidos",
    status_code=201,
    dependencies=[
        Depends(require_roles("cliente-corporativo"))
    ]
)
def crear_pedido(request: PedidoRequest):

    pedido_id = str(uuid.uuid4())

    try:
        with get_connection() as conn:
            with conn.cursor() as cur:

                cur.execute("""
                    INSERT INTO tarea5.pedidos (
                        id,
                        referencia,
                        cliente,
                        monto,
                        estado,
                        simular_fallo
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (
                    pedido_id,
                    request.referencia,
                    request.cliente,
                    request.monto,
                    "PENDIENTE",
                    request.simular_fallo
                ))

                message = add_outbox(
                    cur,
                    pedido_id,
                    "pedido.creado.v1",
                    "pedidos",
                    {
                        "referencia": request.referencia,
                        "cliente": request.cliente,
                        "monto": str(request.monto),
                        "simular_fallo": request.simular_fallo
                    }
                )

    except UniqueViolation:
        raise HTTPException(
            status_code=409,
            detail="La referencia del pedido ya existe"
        )

    return {
        "pedido_id": pedido_id,
        "message_id": message["message_id"],
        "estado": "PENDIENTE",
        "referencia": request.referencia
    }


@app.get(
    "/pedidos/{pedido_id}",
    dependencies=[
        Depends(require_roles(
            "cliente-corporativo",
            "despachador",
            "auditor"
        ))
    ]
)
def consultar_pedido(pedido_id: uuid.UUID):

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT id, referencia, cliente,
                       monto, estado
                FROM tarea5.pedidos
                WHERE id = %s
            """, (pedido_id,))

            row = cur.fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Pedido no encontrado"
        )

    return {
        "pedido_id": str(row[0]),
        "referencia": row[1],
        "cliente": row[2],
        "monto": str(row[3]),
        "estado": row[4]
    }


@app.get(
    "/pedidos/{pedido_id}/factura",
    dependencies=[
        Depends(require_roles(
            "cliente-corporativo",
            "auditor"
        ))
    ]
)
def consultar_factura_pedido(pedido_id: uuid.UUID):

    url = (
        "http://facturacion.logiandes.svc.cluster.local:8051"
        f"/facturas/{pedido_id}"
    )

    try:
        response = requests.get(
            url,
            headers=get_trace_headers(),
            timeout=10
        )

    except requests.RequestException:
        raise HTTPException(
            status_code=503,
            detail="Servicio de facturacion no disponible"
        )

    if response.status_code == 404:
        raise HTTPException(
            status_code=404,
            detail="Factura no encontrada"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="Error en servicio de facturacion"
        )

    return response.json()
