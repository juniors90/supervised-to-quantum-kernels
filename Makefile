# Convenience wrapper around docker compose.  Run `make help`.
-include .env
export
export HOST_UID := $(shell id -u)
export HOST_GID := $(shell id -g)

.DEFAULT_GOAL := help
.PHONY: help build build-lite up down restart logs url shell check check-notes test-notebooks list-notes link-data test-notes test-note freeze clean

help:  ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}'

build:  ## Build the Docker image
	docker compose build

build-lite:  ## Build the image WITHOUT the extras for notebooks/notes (smaller, faster)
	INSTALL_NOTES=0 docker compose build

up:  ## Link the course data (first time), build (cached) and start JupyterLab in the background
	@bash scripts/link_course_data.sh || echo "warning: data links not created (run 'make link-data' to see why); continuing"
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

check-notes:  ## Verify the extra libraries used by notebooks/notes
	docker compose run --rm lab python scripts/check_env.py --notes

test-notebooks:  ## Execute notebooks 01-05 headless (fails on any error)
	docker compose run --rm lab bash -c "scripts/run_notebooks.sh notebooks/0[1-5]*.ipynb"

list-notes:  ## List notebooks/notes and whether their data and libraries are present
	docker compose run --rm lab python scripts/run_notes.py --list

link-data:  ## Link the datasets in notebooks/notes/course next to the notes (make up does it for you)
	bash scripts/link_course_data.sh

test-notes:  ## Execute notebooks/notes headless (skips the ones whose data is missing). ARGS=--strict to fail on skips
	docker compose run --rm lab python scripts/run_notes.py $(ARGS)

test-note:  ## Execute one note: make test-note NOTE=demo_12
	@test -n "$(NOTE)" || { echo "usage: make test-note NOTE=demo_12"; exit 2; }
	docker compose run --rm lab python scripts/run_notes.py --only $(NOTE)

freeze:  ## Save exact installed versions to requirements.lock
	docker compose run --rm lab pip freeze > requirements.lock

clean:  ## Remove container, image and volumes
	docker compose down --rmi local --volumes