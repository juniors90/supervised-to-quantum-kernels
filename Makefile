# Convenience wrapper around docker compose.  Run `make help`.
-include .env
export
export HOST_UID := $(shell id -u)
export HOST_GID := $(shell id -g)

.DEFAULT_GOAL := help
.PHONY: help build up down restart logs url shell check test-notebooks freeze clean

help:  ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}'

build:  ## Build the Docker image
	docker compose build

up:  ## Build (cached) and start JupyterLab in the background
	docker compose up -d --build
	@$(MAKE) --no-print-directory url

down:  ## Stop and remove the container
	docker compose down

restart: down up  ## Restart the container

logs:  ## Follow the container logs
	docker compose logs -f lab

url:  ## Print the JupyterLab URL
	@echo "JupyterLab: http://localhost:$${JUPYTER_PORT:-8888}/lab?token=$${JUPYTER_TOKEN:-quantum}"

shell:  ## Open a shell inside the container
	docker compose run --rm lab bash

check:  ## Verify the environment (library versions + a tiny Qiskit kernel)
	docker compose run --rm lab python scripts/check_env.py

test-notebooks:  ## Execute notebooks 01-05 headless (fails on any error)
	docker compose run --rm lab bash -c "scripts/run_notebooks.sh notebooks/0[1-5]*.ipynb"

freeze:  ## Save exact installed versions to requirements.lock
	docker compose run --rm lab pip freeze > requirements.lock

clean:  ## Remove container, image and volumes
	docker compose down --rmi local --volumes