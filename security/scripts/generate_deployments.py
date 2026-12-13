import json
from copy import deepcopy
from pathlib import Path

output = Path("k8s/apps")
output.mkdir(parents=True, exist_ok=True)

services = {
    "pedidos": [
        "uvicorn",
        "services.pedidos.app:app",
        "--host", "0.0.0.0",
        "--port", "8050"
    ],
    "outbox": [
        "python", "-u", "-m",
        "services.outbox.relay"
    ]
}

for name in [
    "rastreo", "facturacion", "notificaciones",
    "orquestador", "credito", "despacho"
]:
    services[name] = [
        "python", "-u", "-m",
        f"services.{name}.worker"
    ]

for name, command in services.items():

    env = [
        {"name": "PGHOST", "value": "haproxy"},
        {"name": "PGHOSTADDR", "value": "10.0.11.10"},
        {"name": "PGPORT", "value": "5432"},
        {"name": "PGDATABASE", "value": "logi"},
        {"name": "PGUSER", "value": "logiapp"},
        {
            "name": "APP_PASSWORD",
            "valueFrom": {
                "secretKeyRef": {
                    "name": "postgres-credentials",
                    "key": "APP_PASSWORD"
                }
            }
        }
    ]

    volumes = [
        {
            "name": "postgres-ca",
            "configMap": {"name": "postgres-ca"}
        }
    ]

    mounts = [
        {
            "name": "postgres-ca",
            "mountPath": "/app/data/tls/ca",
            "readOnly": True
        }
    ]

    if name == "pedidos":
        env.extend([
            {
                "name": "JWT_ISSUER",
                "value": "https://api.logiandes.local:8443/realms/logiandes"
            },
            {
                "name": "JWT_AUDIENCE",
                "value": "logiandes-api"
            },
            {
                "name": "JWT_JWKS_URL",
                "value": "http://keycloak.logiandes.svc.cluster.local:8080/realms/logiandes/protocol/openid-connect/certs"
            }
        ])

    if name != "pedidos":
        env.extend([
            {
                "name": "RABBITMQ_HOST",
                "value": "logiandes-rabbitmq.logiandes.svc.cluster.local"
            },
            {
                "name": "RABBITMQ_PORT",
                "value": "5671"
            }
        ])

        volumes.extend([
            {
                "name": "rabbitmq-ca",
                "configMap": {"name": "rabbitmq-ca"}
            },
            {
                "name": "rabbitmq-credentials",
                "secret": {"secretName": f"rabbitmq-{name}"}
            }
        ])

        mounts.extend([
            {
                "name": "rabbitmq-ca",
                "mountPath": "/app/messaging/tls",
                "readOnly": True
            },
            {
                "name": "rabbitmq-credentials",
                "mountPath": "/app/messaging/secrets",
                "readOnly": True
            }
        ])

    container = {
        "name": name,
        "image": "logiandes-services:6.0.2",
        "imagePullPolicy": "Never",
        "command": command,
        "env": env,
        "volumeMounts": mounts,
        "securityContext": {
            "allowPrivilegeEscalation": False,
            "capabilities": {"drop": ["ALL"]}
        },
        "resources": {
            "requests": {
                "cpu": "50m",
                "memory": "64Mi"
            },
            "limits": {
                "cpu": "500m",
                "memory": "256Mi"
            }
        }
    }

    if name == "pedidos":
        container["ports"] = [
            {"name": "http", "containerPort": 8050}
        ]

        container["readinessProbe"] = {
            "httpGet": {
                "path": "/health",
                "port": 8050
            },
            "initialDelaySeconds": 5,
            "periodSeconds": 10,
            "timeoutSeconds": 6
        }

        container["livenessProbe"] = {
            "tcpSocket": {"port": 8050},
            "initialDelaySeconds": 15,
            "periodSeconds": 15
        }


    containers = [container]

    if name == "facturacion":
        api = deepcopy(container)

        api["name"] = "facturacion-api"

        api["command"] = [
            "uvicorn",
            "services.facturacion.app:app",
            "--host", "0.0.0.0",
            "--port", "8051"
        ]

        api["env"] = [
            item for item in api["env"]
            if not item["name"].startswith("RABBITMQ_")
        ]

        api["volumeMounts"] = [
            item for item in api["volumeMounts"]
            if item["name"] == "postgres-ca"
        ]

        api["ports"] = [
            {"name": "http", "containerPort": 8051}
        ]

        api["readinessProbe"] = {
            "httpGet": {
                "path": "/health",
                "port": 8051
            },
            "initialDelaySeconds": 5,
            "periodSeconds": 10,
            "timeoutSeconds": 6
        }

        containers.append(api)

    deployment = {
        "apiVersion": "apps/v1",
        "kind": "Deployment",
        "metadata": {
            "name": name,
            "namespace": "logiandes"
        },
        "spec": {
            "replicas": 1,
            "selector": {
                "matchLabels": {"app": name}
            },
            "template": {
                "metadata": {
                    "labels": {"app": name, "sidecar.istio.io/inject": "true"}
                },
                "spec": {
                    "serviceAccountName": name,
                    "automountServiceAccountToken": False,
                    "securityContext": {
                        "runAsNonRoot": True,
                        "runAsUser": 10001,
                        "runAsGroup": 10001,
                        "seccompProfile": {
                            "type": "RuntimeDefault"
                        }
                    },
                    "containers": containers,
                    "volumes": volumes
                }
            }
        }
    }

    path = output / f"{name}-deployment.json"
    path.write_text(
        json.dumps(deployment, indent=2) + "\n"
    )

    print(f"GENERADO: {path}")

print(f"TOTAL DEPLOYMENTS: {len(services)}")
