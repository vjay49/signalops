.PHONY: venv install lint test up down

venv:
	python -m venv .venv

install:
	. .venv/bin/activate && pip install -r requirements.txt

lint:
	. .venv/bin/activate && ruff check . && black --check .

test:
	. .venv/bin/activate && pytest -q

up:
	docker compose --env-file .\.env -f deploy/compose/docker-compose.yml up -d --build

down:
	docker compose --env-file .\.env -f deploy/compose/docker-compose.yml down -v