# CivicFlow AI

A work-in-progress council enquiry triage system. Residents submit enquiries; an LLM will classify and prioritise them; a human approves any reply. See SPEC.md for the full specification.

All test data is invented. No real resident data is used.

## Status

Working:

- FastAPI backend: `/health`, `POST /enquiries`, `GET /enquiries/{id}`
- Input validation: 1 to 2,000 characters, no whitespace-only text
- PostgreSQL storage (SQLAlchemy), running in Docker
- 10 automated tests against a separate test database

Not built yet:

- AI classification, the heating rule, the officer review list, the React form

## Run locally (Windows PowerShell)

    py -3.12 -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    Copy-Item .env.example .env

Edit `.env` and set a dev password (in both places), then:

    docker compose up -d
    python -c "from app.database import engine, Base; import app.models; Base.metadata.create_all(engine)"
    uvicorn app.main:app --reload

Open http://127.0.0.1:8000/docs to try the API.

## Run the tests

    docker compose exec db psql -U civicflow -d civicflow -c "CREATE DATABASE civicflow_test;"
    python -m pytest -v
