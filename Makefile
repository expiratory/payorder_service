.PHONY: up down build logs test migrate makemigrations createsuperuser shell lint format

ifneq (,$(wildcard .env))
    include .env
    export
endif

COMPOSE_FILE ?= docker-compose.yml

DC = docker-compose -f $(COMPOSE_FILE)

up:
	$(DC) up -d

down:
	$(DC) down

build:
	$(DC) build

logs:
	$(DC) logs -f

test:
	$(DC) run --rm app pytest
	$(DC) down

migrate:
	$(DC) run --rm app python manage.py migrate
	$(DC) down

makemigrations:
	$(DC) run --rm app python manage.py makemigrations
	$(DC) down

createsuperuser:
	$(DC) run --rm app python manage.py createsuperuser
	$(DC) down

shell:
	$(DC) run --rm app python manage.py shell
	$(DC) down

lint:
	$(DC) run --rm app ruff check .
	$(DC) down

format:
	$(DC) run --rm app bash -c "ruff check --fix . && ruff format ."
	$(DC) down
