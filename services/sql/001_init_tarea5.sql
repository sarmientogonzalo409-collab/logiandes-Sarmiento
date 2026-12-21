
CREATE SCHEMA IF NOT EXISTS tarea5;

CREATE TABLE IF NOT EXISTS tarea5.pedidos (
    id UUID PRIMARY KEY,
    referencia VARCHAR(100) NOT NULL UNIQUE,
    cliente VARCHAR(100) NOT NULL,
    monto NUMERIC(12,2) NOT NULL CHECK (monto > 0),
    estado VARCHAR(20) NOT NULL DEFAULT 'PENDIENTE'
        CHECK (estado IN (
            'PENDIENTE',
            'CONFIRMADO',
            'CANCELADO'
        )),
    simular_fallo VARCHAR(30),
    creado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    actualizado_en TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS tarea5.outbox (
    message_id UUID PRIMARY KEY,
    pedido_id UUID NOT NULL REFERENCES tarea5.pedidos(id),
    exchange VARCHAR(100) NOT NULL,
    routing_key VARCHAR(100) NOT NULL,
    payload JSONB NOT NULL,
    trace_context JSONB NOT NULL DEFAULT '{}'::jsonb,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    publicado_en TIMESTAMPTZ,
    intentos INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_outbox_pendientes
ON tarea5.outbox (creado_en)
WHERE publicado_en IS NULL;

CREATE TABLE IF NOT EXISTS tarea5.inbox (
    consumidor VARCHAR(50) NOT NULL,
    message_id UUID NOT NULL,
    pedido_id UUID NOT NULL,
    tipo_evento VARCHAR(100) NOT NULL,
    procesado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (consumidor, message_id)
);

CREATE TABLE IF NOT EXISTS tarea5.saga_state (
    pedido_id UUID PRIMARY KEY REFERENCES tarea5.pedidos(id),
    estado VARCHAR(50) NOT NULL,
    motivo TEXT,
    iniciado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    actualizado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    finalizado_en TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS tarea5.creditos (
    pedido_id UUID PRIMARY KEY REFERENCES tarea5.pedidos(id),
    monto NUMERIC(12,2) NOT NULL,
    estado VARCHAR(20) NOT NULL
        CHECK (estado IN ('RESERVADO', 'LIBERADO')),
    actualizado_en TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS tarea5.vehiculos (
    pedido_id UUID PRIMARY KEY REFERENCES tarea5.pedidos(id),
    vehiculo VARCHAR(50) NOT NULL,
    estado VARCHAR(20) NOT NULL
        CHECK (estado IN ('ASIGNADO', 'LIBERADO')),
    actualizado_en TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS tarea5.rastreo (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    pedido_id UUID NOT NULL REFERENCES tarea5.pedidos(id),
    message_id UUID NOT NULL UNIQUE,
    estado VARCHAR(30) NOT NULL,
    registrado_en TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS tarea5.facturas (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    pedido_id UUID NOT NULL UNIQUE REFERENCES tarea5.pedidos(id),
    monto NUMERIC(12,2) NOT NULL,
    message_id UUID NOT NULL UNIQUE,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS tarea5.notificaciones (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    pedido_id UUID NOT NULL REFERENCES tarea5.pedidos(id),
    message_id UUID NOT NULL UNIQUE,
    tipo VARCHAR(50) NOT NULL,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (pedido_id, tipo)
);

CREATE TABLE IF NOT EXISTS tarea5.compensaciones (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    pedido_id UUID NOT NULL REFERENCES tarea5.pedidos(id),
    accion VARCHAR(100) NOT NULL,
    message_id UUID NOT NULL UNIQUE,
    ejecutado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (pedido_id, accion)
);

