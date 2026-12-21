import os
import logging
import threading

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
    OTLPSpanExporter,
)
from opentelemetry.trace.propagation.tracecontext import (
    TraceContextTextMapPropagator,
)

PROPAGATOR = TraceContextTextMapPropagator()

_initialized = False
_lock = threading.Lock()


def setup_tracing(service_name):

    global _initialized

    with _lock:

        if _initialized:
            return trace.get_tracer("logiandes")

        endpoint = os.getenv(
            "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
            "http://tempo.monitoring.svc.cluster.local:4318/v1/traces"
        )

        resource = Resource.create({
            "service.name": service_name,
            "deployment.environment.name": "proyecto-final"
        })

        provider = TracerProvider(resource=resource)

        exporter = OTLPSpanExporter(
            endpoint=endpoint,
            timeout=5
        )

        provider.add_span_processor(
            BatchSpanProcessor(exporter)
        )

        trace.set_tracer_provider(provider)

        previous_factory = logging.getLogRecordFactory()

        def record_factory(*args, **kwargs):

            record = previous_factory(*args, **kwargs)

            context = trace.get_current_span().get_span_context()

            record.trace_id = (
                format(context.trace_id, "032x")
                if context.is_valid else "-"
            )

            record.span_id = (
                format(context.span_id, "016x")
                if context.is_valid else "-"
            )

            return record

        logging.setLogRecordFactory(record_factory)

        _initialized = True

        return trace.get_tracer("logiandes")


def get_trace_headers():

    carrier = {}

    PROPAGATOR.inject(carrier)

    return {
        key: value
        for key, value in carrier.items()
        if key in ("traceparent", "tracestate")
    }


def extract_trace_context(headers):

    carrier = {}

    for key in ("traceparent", "tracestate"):

        value = (headers or {}).get(key)

        if isinstance(value, bytes):
            value = value.decode("ascii", errors="ignore")

        if isinstance(value, str):
            carrier[key] = value

    return PROPAGATOR.extract(carrier)


def instrument_http(app, service_name):

    tracer = setup_tracing(service_name)
    logger = logging.getLogger(service_name)
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter(
            "%(asctime)s %(levelname)s %(message)s"
        ))
        logger.addHandler(handler)

    logger.propagate = False

    @app.middleware("http")
    async def tracing_middleware(request, call_next):

        if request.url.path.startswith("/health"):
            return await call_next(request)

        parent = extract_trace_context(request.headers)

        with tracer.start_as_current_span(
            f"HTTP {request.method}",
            context=parent,
            kind=trace.SpanKind.SERVER,
            record_exception=False,
            set_status_on_exception=False
        ) as span:

            span.set_attribute(
                "http.request.method",
                request.method
            )

            try:
                response = await call_next(request)

                route = request.scope.get("route")

                if route and hasattr(route, "path"):
                    span.update_name(
                        f"{request.method} {route.path}"
                    )

                    span.set_attribute(
                        "http.route", route.path
                    )

                span.set_attribute(
                    "http.response.status_code",
                    response.status_code
                )

                if response.status_code >= 500:
                    span.set_status(
                        trace.StatusCode.ERROR
                    )

                response.headers["X-Trace-ID"] = format(
                    span.get_span_context().trace_id,
                    "032x"
                )

                logger.info(
                    "HTTP method=%s status=%s trace_id=%s",
                    request.method,
                    response.status_code,
                    format(
                        span.get_span_context().trace_id,
                        "032x"
                    )
                )

                return response

            except Exception:
                span.set_status(trace.StatusCode.ERROR)
                raise
