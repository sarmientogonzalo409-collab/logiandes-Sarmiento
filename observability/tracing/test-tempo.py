import json
import time
import uuid
import urllib.request

trace_id = uuid.uuid4().hex
span_id = uuid.uuid4().hex[:16]

now = time.time_ns()

payload = {
    "resourceSpans": [{
        "resource": {
            "attributes": [{
                "key": "service.name",
                "value": {
                    "stringValue": "logiandes-test"
                }
            }]
        },
        "scopeSpans": [{
            "scope": {
                "name": "logiandes-validacion"
            },
            "spans": [{
                "traceId": trace_id,
                "spanId": span_id,
                "name": "validacion-tempo-logiandes",
                "kind": 1,
                "startTimeUnixNano": str(now - 100000000),
                "endTimeUnixNano": str(now),
                "status": {"code": 1}
            }]
        }]
    }]
}

request = urllib.request.Request(
    "http://127.0.0.1:14318/v1/traces",
    data=json.dumps(payload).encode(),
    headers={"Content-Type": "application/json"},
    method="POST"
)

with urllib.request.urlopen(request, timeout=15) as response:
    print("HTTP:", response.status)
    print("Respuesta:", response.read().decode())

print("Trace ID:", trace_id)
print("Span ID:", span_id)

with open("/tmp/logiandes-trace-id.txt", "w") as f:
    f.write(trace_id)
