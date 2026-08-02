.PHONY: test test-unit test-db test-api test-framework test-contract test-frontend lint dev-backend dev-frontend install-dev

install-dev:
	pip install -e ".[dev]"

test:
	pytest -v

test-unit:
	pytest tests/unit/ -v -m unit

test-db:
	pytest tests/db/ -v -m db

test-api:
	pytest tests/api/ -v -m api

test-framework:
	pytest tests/framework/ -v -m framework

test-contract:
	pytest tests/contract/ -v -m contract

test-frontend:
	cd frontend && npx vitest run

lint:
	cd frontend && npx eslint .

dev-backend:
	AWS_PROFILE=data-lake backend/.venv/bin/uvicorn backend.main:app --reload --port 8080

dev-frontend:
	cd frontend && npm run dev -- -p 3001
