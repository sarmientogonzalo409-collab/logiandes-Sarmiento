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
        "image": "logiandes-services:8.0.0",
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


    # TAREA 7 - ESCALABILIDAD

    resource_profiles = {
        "pedidos": ("200m", "500m", "96Mi", "256Mi"),
        "credito": ("100m", "500m", "64Mi", "256Mi"),
        "despacho": ("100m", "500m", "64Mi", "256Mi"),
        "facturacion": ("75m", "500m", "64Mi", "256Mi"),
        "facturacion-api": ("50m", "500m", "64Mi", "256Mi"),
        "notificaciones": ("75m", "500m", "64Mi", "256Mi"),
        "orquestador": ("300m", "1000m", "64Mi", "256Mi"),
        "outbox": ("150m", "500m", "64Mi", "256Mi"),
        "rastreo": ("125m", "500m", "64Mi", "256Mi")
    }

    def local_probe(port, route, period, timeout, failures):
        code = (
            "from urllib.request import urlopen; "
            f"urlopen('http://127.0.0.1:{port}{route}', "
            f"timeout={timeout - 1}).close()"
        )

        return {
            "exec": {
                "command": ["python", "-c", code]
            },
            "periodSeconds": period,
            "timeoutSeconds": timeout,
            "failureThreshold": failures
        }

    for app in containers:

        app["image"] = "logiandes-services:8.0.0"

        cpu_req, cpu_lim, ram_req, ram_lim = (
            resource_profiles[app["name"]]
        )

        app["resources"] = {
            "requests": {
                "cpu": cpu_req,
                "memory": ram_req
            },
            "limits": {
                "cpu": cpu_lim,
                "memory": ram_lim
            }
        }

        if app["name"] in ["pedidos", "facturacion-api"]:

            port = 8050 if app["name"] == "pedidos" else 8051

            app["startupProbe"] = local_probe(
                port, "/health/live", 5, 4, 24
            )

            app["readinessProbe"] = local_probe(
                port, "/health", 10, 6, 3
            )

            app["livenessProbe"] = local_probe(
                port, "/health/live", 15, 4, 3
            )

        else:

            app["startupProbe"] = local_probe(
                8081, "/health/startup", 5, 4, 24
            )

            app["readinessProbe"] = local_probe(
                8081, "/health/ready", 10, 4, 3
            )

            app["livenessProbe"] = local_probe(
                8081, "/health/live", 15, 4, 3
            )

    # HPA y KEDA administraran el numero de replicas.
    if name in ["pedidos", "notificaciones", "rastreo"]:
        deployment["spec"].pop("replicas", None)

    # Separar API y consumidor de Facturacion.
    if name == "facturacion":

        worker = deepcopy(deployment)

        worker["metadata"]["name"] = "facturacion-worker"

        worker["spec"]["selector"]["matchLabels"]["app"] = (
            "facturacion-worker"
        )

        worker["spec"]["template"]["metadata"]["labels"]["app"] = (
            "facturacion-worker"
        )

        worker["spec"]["template"]["spec"]["containers"] = [
            deepcopy(containers[0])
        ]

        worker["spec"].pop("replicas", None)

        worker_path = output / "facturacion-worker-deployment.json"

        worker_path.write_text(
            json.dumps(worker, indent=2) + "\n"
        )

        print(f"GENERADO: {worker_path}")

        # Deployment original reservado para la API.
        pod_spec = deployment["spec"]["template"]["spec"]

        pod_spec["containers"] = [deepcopy(containers[1])]

        pod_spec["volumes"] = [
            volume for volume in pod_spec["volumes"]
            if volume["name"] == "postgres-ca"
        ]

    path = output / f"{name}-deployment.json"
    path.write_text(
        json.dumps(deployment, indent=2) + "\n"
    )

    print(f"GENERADO: {path}")

print(f"TOTAL DEPLOYMENTS: {len(services) + 1}")
