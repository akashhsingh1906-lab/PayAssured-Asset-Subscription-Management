# PayAssured — Smart IT Asset & Subscription Management

A responsive React/Vite frontend, FastAPI REST API starter, PostgreSQL schema, and static dashboard preview for managing company IT assets and SaaS subscriptions.

## Features
- Dashboard KPIs for assets, employees, recurring spend, and renewals.
- Asset inventory with employee assignment/unassignment.
- Employee directory and subscription license utilization.
- Monthly-equivalent subscription spend calculation.
- Responsive React frontend and interactive static preview at the repository root.
- FastAPI endpoints, API docs, PostgreSQL schema, and CI workflows.

## React frontend
```bash
cd frontend
npm install
npm run dev
``

## FastAPI backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs. The current API uses in-memory sample records and resets when the process restarts. The React UI currently uses its own seeded client-side data and is not yet synchronized with API records.

## Database
`db/schema.sql` defines PostgreSQL tables and integrity constraints. The API starter is not yet connected to PostgreSQL; add a persistent repository/migration layer before production use.

## Tests and build
```bash
cd backend && pytest -q
cd frontend && npm install && npm run build
``

## Deployment
A GitHub Pages workflow is included for the static root dashboard. Enable **Settings → Pages → Build and deployment → Source: GitHub Actions** in the repository to allow deployment. The API requires a separate Python hosting service and a managed PostgreSQL database.

## Remaining production work
Authentication, role-based authorization, persistent DB integration, audit logging, secure secret management, API/UI integration, and real UI screenshots are not included. This repository is an assignment demo/starter, not a production-ready asset system.
