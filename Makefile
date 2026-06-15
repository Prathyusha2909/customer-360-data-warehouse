.PHONY: install data etl api test lint up down

install:
	python -m pip install -r requirements-dev.txt

data:
	python scripts/generate_sample_data.py

etl: data
	python -m src.etl.pipeline

api:
	uvicorn src.api.main:app --reload

test:
	python -m pytest

lint:
	ruff check .

up:
	docker compose up --build

down:
	docker compose down -v

