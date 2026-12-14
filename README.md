# PayAssured — Smart IT Asset & Subscription Management

A full-stack assignment demo with a React/Vite dashboard, FastAPI REST API, and SQLAlchemy persistence (SQLite locally; PostgreSQL in deployment).

## Implemented
- Live dashboard metrics backed by API data.
- Employee directory: create, list, delete; duplicate email protection.
- Asset inventory: create, list, assign/unassign, delete; serial-number uniqueness.
- SaaS subscriptions: create, list, delete; seat validation and monthly-equivalent spend.
- Renewal date tracking and responsive dashboard.
- Persistent database via SQLAlchemy; SQLite by default and PostgreSQL via `DATABASE_URL`.
- Health endpoint checks database connectivity; OpenAPI docs at `/docs`.

## Run locally

### Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend (new terminal)
```bash
cd frontend
npm install
# Optional: set VITE_API_URL=http://localhost:8000 in frontend/.env.local
npm run dev
```

Open the Vite URL shown in the terminal. API docs: http://localhost:8000/docs. The default local database is `backend/payassured.db` and is created automatically with demo records on first startup.

## Environment variables

Backend:
- `DATABASE_URL`: SQLAlchemy URL. Defaults to `sqlite:///./payassured.db`; use a managed PostgreSQL URL for hosted deployments.
- `CORS_ORIGINS`: comma-separated allowed frontend origins; defaults to `*` for the assignment demo.

Frontend:
- `VITE_API_URL`: backend base URL; defaults to `http://localhost:8000`.

See `.env.example`.

## Tests and production build
```bash
cd backend
pip install -r requirements.txt
PYTHONPATH=. pytest -q
cd ../frontend
npm ci
npm run build
```

GitHub Actions runs backend tests and the frontend production build on pushes and pull requests.

## Deployment
A Render Blueprint is provided in `render.yaml` for a Python API service and static React site. Connect the repository in Render and create the Blueprint. Configure a persistent PostgreSQL database and set `DATABASE_URL` to its internal connection string before using real data. The Render blueprint's static site expects the API at `https://payassured-api.onrender.com`; if Render assigns a different URL, update `VITE_API_URL` in the static-site environment and redeploy.

GitHub Pages can host only the static frontend; it cannot host the FastAPI backend or its database. Use Render (or equivalent) for the full-stack deployment.

## Assignment submission notes
- Use demo/sample data only; do not enter confidential company information.
- Authentication, role-based access control, audit trails, and automated database migrations are outside this assignment-demo scope and would be required before production use.
- Add genuine screenshots from a running local or deployed instance to `screenshots/` before submission. Do not use mock screenshots as evidence.
