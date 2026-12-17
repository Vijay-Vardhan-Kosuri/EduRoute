# EduRoute Architecture

## 1. High-Level Architecture

EduRoute uses a clean monorepo separating the React/TypeScript SPA (`frontend/`) from the Django/DRF/Channels backend (`backend/`), orchestrated locally or in production via Docker Compose.

- **Presentation Layer**: React 18, TypeScript, Vite, Tailwind CSS, TanStack Query, Leaflet (OpenStreetMap), Recharts.
- **API & Realtime Layer**: Django REST Framework (`/api/v1/`) with SimpleJWT authentication and Django Channels WebSockets (`/ws/tracking/school/<id>/`).
- **Service Layer**: Domain rules live in dedicated `services.py` modules (`AuthorizationService`, `AllocationService`, `TripService`, `TrackingService`, `NotificationService`, `FinanceService`, `AuditService`).
- **Data Layer**: Normalized relational schema (MySQL 8 primary, SQLite test/dev fallback) with UUID primary keys, soft-deletion support (`SoftDeleteModel`), and school-level scoping (`SchoolScopedModel`).

## 2. RBAC & Security Model

1. **Authentication**: JWT access/refresh tokens with rotation and blacklisting via `rest_framework_simplejwt`. Login throttling and `LoginActivity` auditing.
2. **Authorization**:
   - `Role` → `RolePermission` → `Permission` (50 granular permissions across 10 roles, 213 default mappings).
   - `HasPermission(code)` and `IsSuperAdmin` DRF permission classes enforce authorization independently on every backend endpoint.
   - `SchoolIsolationMixin` restricts non-Super-Admin queries to the authenticated user's school.
   - Object-level parent-child isolation ensures parents can only view students linked via `StudentGuardian`.
3. **Audit Logging**: `RequestAuditMiddleware` and `AuditService` log mutating API operations while redacting sensitive keys (`password`, `token`, `secret`, `card_number`, `cvv`).

## 3. Real-Time GPS & Payment Adapters

- **GPS**: `GPSProviderAdapter` abstracts telemetry ingestion. `SimulatedGPSAdapter` tags every location record with `is_simulated=True` and `source="simulated"`. The UI explicitly surfaces both `SIMULATED (Dev)` and `stale` / `unavailable` states.
- **Payments**: Payments recorded in dev/test mode are explicitly flagged with `is_test_payment=True`. No raw card numbers or CVVs are persisted.
