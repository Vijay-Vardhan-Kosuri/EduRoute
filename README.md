# EduRoute — School Transport Management System

EduRoute is a production-oriented, full-stack School Transport Management System built with **Django REST Framework**, **Django Channels**, **Celery**, **Redis**, **MySQL/SQLite**, **React + TypeScript + Vite**, **Tailwind CSS**, **TanStack Query**, **Recharts**, and **Leaflet (OpenStreetMap)**.

## Key Features

- **10-Role RBAC System**: Super Admin, School Admin, Transport Manager, Transport Coordinator, Accountant, Driver, Bus Attendant, Teacher, Parent/Guardian, and Student — backed by configurable permissions (`role_permissions`), object-level ownership checks, and school-level data isolation.
- **21 Modular Django Apps**: `core`, `schools`, `accounts`, `authorization`, `audit`, `students`, `parents`, `staff`, `vehicles`, `stops`, `routes`, `allocations`, `trips`, `tracking`, `attendance`, `notifications`, `finance`, `maintenance`, `incidents`, `reports`, and `support`.
- **Real-Time GPS Tracking**: Provider adapter architecture (`SimulatedGPSAdapter` + `GenericHTTPGPSAdapter`), WebSocket broadcasting via Django Channels, stale-signal detection, and clear `[SIMULATED]` UI tagging when physical GPS hardware is not connected.
- **Core Business Workflows**:
  - Route capacity enforcement and duplicate allocation prevention.
  - Driver license expiry checks and vehicle availability locking during maintenance.
  - Concurrent trip prevention and strict trip status state machine.
  - Boarding/drop-off attendance with automatic in-app parent notifications.
  - Transport fee invoicing, test-mode payment adapter, duplicate payment prevention, and receipt generation.
  - Incident/emergency workflows with parent route broadcasts.
  - Real ORM-backed role dashboards and CSV exports.
- **OpenAPI / Swagger Documentation**: Available at `/api/docs/` and `/api/redoc/`.
- **CI/CD**: 6 GitHub Actions workflows in `.github/workflows/` (`backend-ci.yml`, `frontend-ci.yml`, `integration-tests.yml`, `security-checks.yml`, `code-quality.yml`, `docker-build.yml`).

## Quick Start (Local Development)

### Backend

```bash
cd backend
python manage.py migrate
python manage.py seed_eduroute
python manage.py runserver
```

API base URL: `http://localhost:8000/api/v1/`  
Swagger UI: `http://localhost:8000/api/docs/`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend URL: `http://localhost:5173`

### Docker Compose (MySQL + Redis + Daphne + Celery + Nginx)

```bash
cp .env.example .env
docker compose up --build
```

## Demo Accounts

All seeded accounts share the local development password: **`EduRoute@2026!`**

| Role | Email |
|------|-------|
| Super Admin | `superadmin@eduroute.local` |
| School Admin (Oakridge) | `admin@oakridge.local` |
| School Admin (Greenwood) | `admin@greenwood.local` |
| Transport Manager | `manager@oakridge.local` |
| Transport Coordinator | `coordinator@oakridge.local` |
| Accountant | `accountant@oakridge.local` |
| Driver | `driver1@oakridge.local` |
| Bus Attendant | `attendant1@oakridge.local` |
| Teacher | `teacher@oakridge.local` |
| Parent / Guardian | `parent1@oakridge.local` |
| Student | `student1@oakridge.local` |

## Testing

```bash
# Backend
cd backend
python -m pytest -v

# Frontend
cd frontend
npm run test
```

## Project Structure

```text
EduRoute/
├── backend/
│   ├── config/          # Django settings (base/dev/prod/test), ASGI, WSGI, Celery, URLs
│   ├── apps/            # 21 modular domain applications
│   ├── tests/           # Pytest suite (auth, RBAC/security, acceptance scenarios)
│   └── requirements/    # base.txt, dev.txt, prod.txt
├── frontend/
│   └── src/
│       ├── api/         # Axios client with JWT refresh interceptor & typed endpoints
│       ├── components/  # Reusable enterprise UI components
│       ├── layouts/     # Responsive AppShell with role-filtered sidebar
│       ├── modules/     # 16 domain pages (Dashboard, Tracking, Fleet, Finance, etc.)
│       ├── permissions/ # AuthProvider, PermissionGate, ProtectedRoute
│       └── types/       # TypeScript domain interfaces
├── docker/              # Backend & frontend Dockerfiles, Nginx config, MySQL init
├── .github/workflows/   # 6 functional CI/CD workflows
├── docker-compose.yml
└── docs/
```

## Documentation

- [Architecture Overview](docs/architecture.md)
