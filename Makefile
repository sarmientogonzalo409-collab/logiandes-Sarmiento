SHELL := /bin/bash

CONTEXT ?= kind-logiandes-final
CLUSTER ?= logiandes-final
NAMESPACE ?= logiandes
IMAGE ?= logiandes-services:8.0.0

KUBECTL := kubectl --context $(CONTEXT)

.DEFAULT_GOAL := help

.PHONY: help build load generate migrate deploy observability test status validate

help:
	@echo "LogiAndes - Proyecto Final"
	@echo "make build          Construir imagen"
	@echo "make load           Cargar imagen en KIND"
	@echo "make generate       Generar manifiestos"
	@echo "make migrate        Aplicar migracion SQL"
	@echo "make deploy         Desplegar microservicios"
	@echo "make observability  Aplicar configuracion observabilidad"
	@echo "make test           Ejecutar pruebas JWT y SAGA"
	@echo "make status         Consultar estado del entorno"
	@echo "make validate       Validar archivos del repositorio"

build:
	docker build -t $(IMAGE) .

load:
	kind load docker-image $(IMAGE) --name $(CLUSTER)

generate:
	python3 security/scripts/generate_deployments.py

migrate:
	docker exec -i -u postgres logiandes-data-pg3-1 psql -X -v ON_ERROR_STOP=1 -d logi < observability/tracing/migrations/002_outbox_trace_context.sql

deploy:
	$(KUBECTL) -n $(NAMESPACE) apply -f k8s/apps/

observability:
	$(KUBECTL) apply -f observability/grafana/loki-datasource.yaml
	$(KUBECTL) apply -f observability/grafana/tempo-datasource.yaml
	$(KUBECTL) apply -f observability/alerts/logiandes-slo.json
	$(KUBECTL) apply -f observability/grafana/logiandes-slo-configmap.json

test:
	python3 security/tests/proyecto-final/test_client_credentials_final.py
	python3 security/tests/proyecto-final/test_saga_jwt_final.py

status:
	$(KUBECTL) get nodes
	$(KUBECTL) -n $(NAMESPACE) get pods
	$(KUBECTL) -n $(NAMESPACE) get scaledobjects
	$(KUBECTL) -n monitoring get pods

validate:
	python3 -m py_compile security/scripts/generate_deployments.py
	python3 -m py_compile services/common/tracing.py
	python3 -m py_compile observability/slo/generate_rules.py
	python3 -m py_compile observability/grafana/generate_slo_dashboard.py
	python3 -m py_compile docs/finops/calculate_costs.py
	git diff --check
