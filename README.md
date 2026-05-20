# DataVault

An enterprise-grade Data Quality & Observability Platform designed to monitor dataset integrity, track schema evolution, and manage data incidents natively.

## Architecture

DataVault is designed as a localized, full-stack application that provides immediate observability without external cloud dependencies.

- **Frontend**: Next.js 14 (App Router) + TypeScript. Uses Zustand for state management and Tailwind CSS for styling. Data visualizations are powered by D3.js and Recharts.
- **Backend**: Python 3.11 with Django 4.2 and Django REST Framework. Follows a modular app architecture (`apps/catalog`, `apps/profiling`, etc.).
- **Processing Engine**: Leverages `pandas`, `numpy`, and `scipy` for statistical profiling, with optional `PySpark` integration for large datasets.
- **Orchestration**: Uses `APScheduler` embedded within Django to run daily ETL-like quality checks, removing the need for external orchestrators like Airflow.
- **Database**: Defaults to SQLite for immediate execution, fully compatible with PostgreSQL via the `DATABASE_URL` environment variable.

## Features

- **Automated Profiling**: Calculates column-level statistics (cardinality, skew, percentiles, null rates) on automated schedules.
- **Rules Engine**: Evaluates constraints (uniqueness, freshness, custom SQL/pandas queries) against active data sources.
- **Drift Detection**: Employs statistical tests (KS-test, PSI, Chi-Square) to detect distribution drift.
- **Schema Tracking**: Logs added, dropped, or modified columns and flags breaking changes.
- **Incident Management**: Automatically provisions P1-P4 incidents upon rule failure, complete with SLA tracking.
- **AI Integration**: Integrates with Google Gemini for automated root-cause analysis of incidents.

## Local Development Setup

To run the platform locally, you will need three terminals.

### 1. Backend

Navigate to the `backend` directory, create a virtual environment, and start the Django server:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp ../.env.example .env

python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

### 2. Frontend

Navigate to the `frontend` directory and start the Next.js development server:

```bash
cd frontend
npm install
npm run dev
```

### 3. Verification

Access the console at `http://localhost:3000`. The backend API runs on `http://localhost:8000`.

**Test Credentials:**
- Admin: `admin` / `admin`
- Steward: `steward` / `steward`
- Viewer: `viewer` / `viewer`

## Connectors

DataVault currently supports the following data source connectors:
- **CSV / Parquet** (Local filesystem)
- **PostgreSQL**
- **Snowflake**
- **REST API**
<!-- update 0 -->
<!-- update 2 -->
<!-- update 6 -->
<!-- update 7 -->
<!-- update 13 -->
