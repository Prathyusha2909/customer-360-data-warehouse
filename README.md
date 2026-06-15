# Customer 360 Data Warehouse & BI Platform

A portfolio-ready analytics platform that consolidates CRM, sales, support, marketing, and
billing data into a PostgreSQL star schema. It includes deterministic sample data, a Pandas ETL
pipeline, data-quality validation, FastAPI analytics endpoints, Power BI views and DAX measures,
Docker orchestration, tests, and CI.

## Business Problem

Customer information is commonly fragmented across operational systems, producing inconsistent
reporting and incomplete customer insight. This project creates one governed Customer 360 layer
for executive reporting, customer analytics, regional analysis, and operational KPIs.

## Architecture

```text
CRM + Sales + Support + Marketing + Billing CSVs
                         |
                  Python / Pandas ETL
                         |
              Cleansing + Data Validation
                         |
             PostgreSQL Customer 360 DW
                         |
       Star Schema + Analytics and BI Views
                    /          \
             FastAPI          Power BI
```

See [the detailed architecture](docs/architecture.md) and
[data dictionary](docs/data_dictionary.md).

## Features

- Integrates six deterministic source files representing five business domains
- Validates schema, uniqueness, foreign keys, dates, monetary values, and score ranges
- Loads conformed customer, product, region, date, and channel dimensions
- Models transaction, support ticket, and marketing engagement facts at explicit grains
- Calculates CLV, retention, churn, repeat purchase rate, AOV, revenue growth, and support KPIs
- Exposes analytics through documented FastAPI endpoints and OpenAPI
- Provides Power BI-ready views, dashboard plan, and reusable DAX measures
- Runs locally through Docker Compose and validates changes in GitHub Actions

## Quick Start

### Docker

```bash
docker compose up --build
```

This starts PostgreSQL, generates sample data, runs the ETL, and launches the API.

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- PostgreSQL: `localhost:5432`, database/user/password: `customer360`

### Local Python

Start PostgreSQL first, then:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements-dev.txt
copy .env.example .env  # Windows; use `cp` on macOS/Linux
python scripts/generate_sample_data.py
python -m src.etl.pipeline
uvicorn src.api.main:app --reload
```

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/kpis/overview` | Revenue, profit, customers, orders, AOV, repeat purchase rate |
| GET | `/kpis/revenue?months=12` | Monthly revenue, profit, orders, and growth |
| GET | `/kpis/retention?period_months=6` | Period-over-period customer retention |
| GET | `/kpis/churn?period_months=6` | Period-over-period customer churn |
| GET | `/kpis/support` | Ticket volume, resolution time, and satisfaction |
| GET | `/customers/top?limit=10` | Highest-value customers |
| GET | `/analytics/customer-segments` | Behavioral RFM-style segments |
| GET | `/analytics/lifetime-value?limit=20` | CLV summary and customer ranking |

## Repository Layout

```text
src/api/                FastAPI routes and SQL analytics service
src/etl/                Extraction, validation, transformation, and loading
sql/                    Warehouse DDL and analytics/Power BI views
scripts/                Deterministic synthetic source-data generator
powerbi/                Dashboard instructions and DAX measures
docs/                   Architecture and data dictionary
tests/                  ETL and API tests
docker-compose.yml      PostgreSQL, one-shot ETL, and API services
```

## Development

```bash
python -m pytest --cov=src
ruff check .
```

The generated CSV files are intentionally ignored by Git. Recreate the same dataset at any time
with `python scripts/generate_sample_data.py --seed 360 --customers 500`.

## Resume Summary

**Customer 360 Data Warehouse & BI Platform** | Python, SQL, PostgreSQL, Pandas, FastAPI,
Power BI, Docker

- Designed a Customer 360 warehouse integrating CRM, sales, support, marketing, and billing data.
- Built validated ETL pipelines and a PostgreSQL star schema with conformed dimensions.
- Implemented CLV, retention, churn, repeat purchase, revenue, regional, and support analytics.
- Exposed KPI services with FastAPI and created Power BI-ready SQL views and DAX measures.

