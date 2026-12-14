# PayAssured — Smart IT Asset & Subscription Management

Responsive asset and SaaS subscription management demo. The repository includes a browser-based dashboard, a FastAPI REST API starter, and a PostgreSQL schema.

## Features
- Overview KPIs for assets, employees, recurring spend, and upcoming renewals.
- Asset inventory and employee assignment visibility.
- Employee directory and software subscription/license utilization.
- Monthly-equivalent recurring spend calculation.
- Responsive layout and basic record creation interactions.
- FastAPI endpoints and relational PostgreSQL schema.

## Run the dashboard
Open `index.html` in a browser, or serve the repository root with `python -m http.server 8080` and visit http://localhost:8080.

## Run the API
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs. Demo API records currently use in-memory storage and reset when the process restarts.

## Database
`db/schema.sql` defines the PostgreSQL tables and constraints. The API starter is not yet wired to this schema; connect a persistent repository/migration layer before production use.

## Verification / limitations
The API tests can be run with `cd backend && pytest -q`. This is an assignment demo, not a production-ready service: authentication, authorization, persistent DB integration, audit logging, and deployment configuration remain required. Dashboard records are seeded client-side demo data; they are not yet synchronized with API records.

## Screenshots
Capture genuine screenshots after running the dashboard and add them under `screenshots/`. No fabricated screenshots are included.
