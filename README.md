# Solar Platform

A modern web-based solar design platform for solar companies. Enter a customer
address and instantly generate a rooftop solar design, panel layout, energy and
financial analysis, and a branded PDF proposal.

Inspired by OpenSolar and PVsyst, built as a clean, web-first SaaS.

## Features

- **Auto roof analysis** from any address via the Google Maps Solar API
- **3 design modes** generated automatically: Max Production, Best Payback, Lowest Cost
- **Interactive panel layout** rendered on a Mapbox satellite map (panels colored by yield, hover for details)
- **Full financial model** — savings, payback, ROI, NPV, LCOE, CO₂ offset, 25-year breakdown
- **Loss/derate breakdown** (inverter, temperature, wiring, soiling, shading, mismatch, availability)
- **Branded PDF proposals** generated server-side with ReportLab
- **Project pipeline** with statuses (draft → designed → proposal sent → won/lost)
- **JWT auth**, per-user data isolation

## Tech Stack

**Frontend:** Next.js 14 (App Router) · TypeScript (strict) · Tailwind CSS ·
Mapbox GL JS + turf.js · Recharts · Zustand · React Hook Form + Zod · Axios · Lucide

**Backend:** Python 3.11 · FastAPI · SQLAlchemy 2.0 (async) · PostgreSQL · Alembic ·
Redis (caching) · Celery · ReportLab/WeasyPrint · httpx · python-jose + passlib · Pydantic v2

**External APIs:** Google Maps Solar API · Google Geocoding API · NREL PVWatts v8 · Mapbox

**Infra:** Docker + Docker Compose (Postgres, Redis, backend, frontend)

## Prerequisites

- Docker + Docker Compose
- Google Maps API key (Solar API + Geocoding enabled)
- NREL API key (free at developer.nrel.gov — `DEMO_KEY` works for light testing)
- Mapbox token (free tier)

## Quick Start

```bash
git clone https://github.com/minjunggho/solar-design-engine.git
cd solar-design-engine
cp .env.example .env          # then fill in your API keys
docker-compose up --build
```

- Frontend: http://localhost:3000
- Backend API docs (Swagger): http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

Register an account, create a project with a real address, open the design page,
and click **Generate Auto-Design**.

## Architecture

```
frontend (Next.js)  ──HTTP──►  backend (FastAPI)
                                  ├─ services/google_solar.py  → Google Solar + Geocoding (Redis-cached)
                                  ├─ services/pvwatts.py       → NREL fallback
                                  ├─ services/calculation.py   → pure PV + financial math
                                  ├─ services/auto_design.py   → 3 design strategies
                                  └─ services/proposal.py      → ReportLab PDF
                                  ▼
                          PostgreSQL  +  Redis
```

The **calculation engine** (`backend/app/services/calculation.py`) is pure
functions only — no I/O — so it is fully unit-testable. Google Solar API responses
are cached in Redis for 30 days (key `solar:building:{lat}:{lng}`) so a location is
never fetched twice.

## Development (without Docker)

**Backend**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
pytest                       # run calculation-engine tests
```

**Frontend**
```bash
cd frontend
npm install
npm run dev
```

## API Overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Create account, returns user + token |
| POST | `/api/v1/auth/login` | OAuth2 password login |
| GET/PUT | `/api/v1/auth/me` | Current user |
| GET/POST | `/api/v1/projects` | List / create projects |
| GET/PUT/DELETE | `/api/v1/projects/{id}` | Project CRUD |
| POST | `/api/v1/solar/analyze` | Geocode + Google Solar analysis |
| POST | `/api/v1/solar/auto-design` | Generate 3 designs |
| POST | `/api/v1/solar/select-design` | Mark a design active |
| POST | `/api/v1/proposals/generate` | Build PDF proposal |
| GET | `/api/v1/proposals/{id}/pdf` | Download PDF |

## Notes & Disclaimers

All Solar API output is **modeled estimates**. Actual production varies with
weather, shading, and maintenance. Final designs are subject to site survey,
structural assessment, and electrical inspection by a licensed engineer.

For MVP, JWTs are stored in `localStorage`; in production use httpOnly cookies.
