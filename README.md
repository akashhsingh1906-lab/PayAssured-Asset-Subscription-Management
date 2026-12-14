# PayAssured — Smart IT Asset & Subscription Management

Full-stack internship assignment implementation.

## Stack
- React 18 + Vite + Recharts
- FastAPI + SQLAlchemy 2 + Pydantic
- PostgreSQL (SQLite used for automated tests)

## Features
- Employee create, list, search, update and department/status filters
- IT asset create, list, search, sorting, assignment/unassignment and warranty tracking
- Software subscription create, list, update, renewal, billing-cycle calculations and license utilization
- Dashboard metrics, recurring expense breakdowns, upcoming renewals and warranty alerts
- Seed data with fictional sample employees, assets and subscriptions
- FastAPI interactive API docs at `/docs`

## Run locally
See [the full project README](./payassured-fullstack/README.md) for prerequisites, environment variables, database setup, API routes and detailed run instructions.

### Backend
```bash
cd payassured-fullstack/backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Set DATABASE_URL to your PostgreSQL database in .env
python seed.py
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd payassured-fullstack/frontend
npm install
cp .env.example .env
npm run dev
```

## Tests
Backend automated tests:
```bash
cd payassured-fullstack/backend
pytest -q
```

## Assignment verification status
- Backend automated tests: 5 passing in the isolated SQLite test environment.
- PostgreSQL-backed end-to-end run: not yet verified in this environment.
- Frontend production build: not verified because dependency installation timed out in this environment.
- Genuine application screenshots: not yet captured.
- Public live deployment: not configured.

Do not treat the unverified items above as completed. Capture screenshots from a running app and verify both services against PostgreSQL before final submission.

## Notes
All seed data is fictional. No production credentials are included. This is an internship-assignment/demo application, not a hardened production system; authentication, role-based permissions, migrations and audit history are future hardening items.
