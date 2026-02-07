# Manifest für die API-Entwicklung (Modular Home-Worker) 🧭

**Version:** 1.0  
**Letzte Änderung:** 2026-02-07  
**Maintainer:** team@modular-home.local

Kurzbeschreibung: Verbindliche Regeln für Architektur, API-Design, Sicherheit, Observability, Tests und CI, mit dem Ziel: robuste, wartbare und auditierbare Services.

---

## TL;DR — Quick Checklist ✅
- [ ] Alle Endpunkte unter `/api/v1` und Router in `main.py` registriert
- [ ] Modules: `./modules/{category}/{resource}.py` (nur eine Ebene)
- [ ] Keine Side-Effects beim Import (Initialization via Startup/Dependencies)
- [ ] `response_model` für 2xx-Responses + Pydantic v2
- [ ] `X-Request-ID` (UUID v4) in Header & Logs
- [ ] Rate-Limits: global 60/min, `ai` 10/min
- [ ] Tests: Happy Path, Validation, Auth, RateLimit, InternalError
- [ ] CI: Lint → Tests → Contract-Tests (Schemathesis)

---

## Quick Start (Dev)
- Setup env: `python -m venv .venv && .venv\Scripts\activate`
- Install: `uv install` oder `poetry install`
- Run tests: `uv run test` oder `pytest -q`
- Lint: `ruff check .`  
- Start dev server: `uv run start` (config via env)

---

## Struktur & Dateien (File Layout)
Empfohlenes Repo-Schema:

```
/ (repo root)
├─ manifest.md
├─ manifest.yaml             # machine-readable manifest
├─ pyproject.toml / uv.lock
├─ modules/
│  ├─ smarthome/
│  │  ├─ tv.py
│  │  └─ _utils.py
│  └─ ai/
│     └─ vision.py
├─ schemas/
│  ├─ accepted_response.py
│  └─ error_response.py
├─ tests/
└─ .github/workflows/
```

---

## 1. Architektur-Prinzipien

### API-Versionierung & Router-Registration
- Zentrale Version: `/api/v1`. Router werden nur in `main.py` registriert (`app.include_router(router, prefix="/api/v1")`).
- Breaking Changes → Major Version bump (eindeutig dokumentieren im Changelog + manifest.yaml).

### Autodiscovery & File-Naming
- Scanner: Nur Top-Level `.py` Module ohne `_` Prefix (keine `__init__.py`) mit `router` export.
- Lade-Reihenfolge deterministisch alphabetisch `category/resource`.

### Side-Effect Freedom
- Imports dürfen keine DB-/Netzwerk-/Hardware-Verbindungen öffnen oder Background-Jobs starten.
- Initialisierung via FastAPI Startup/Shutdown Events oder Lazy-Init (Dependencies).

---

## 2. API-Design & Semantik

### Patterns
- Action/RPC: `smarthome`, `ai` — `PUT`/`PATCH` für idempotente Zustandsänderungen, `POST` für Jobs/Aktionen.
- REST: `data`, `finance` — Ressourcen-CRUD mit standardisierten Endpoints.

### Response-Policy
- 2xx with body → `response_model` (Pydantic v2).
- No `204` (immer ein Body). `202 Accepted` → dediziertes `AcceptedResponse`.

---

## 3. Models, Typing & Schema
- Pydantic v2 mandatory.
- Strict typing: `Literal` / `Enum` für States.
- Jedes Feld: `Field(description=..., examples=[...])`.

Beispiele (Pydantic v2):
```python
from pydantic import BaseModel, Field
from typing import Literal, Optional

class AcceptedResponse(BaseModel):
    status: Literal["accepted"] = Field("accepted", description="State")
    job_id: str = Field(..., description="Job identifier")
    poll_url: Optional[str] = Field(None, description="Optional poll URL")

class ErrorResponse(BaseModel):
    status: Literal["error"] = Field("error")
    error_code: str
    message: str
    request_id: str
```

---

## 4. Sicherheit, Config & Secrets
- Config via Environment Variables (`Pydantic BaseSettings`). `.env` nicht committed.
- API-Key auth via header `X-API-Key` (verify_api_key dependency).
- CORS & Security Headers: Restriktive Defaults, konfigurierbar via Env.

---

## 5. Observability, Tracing & Logging
- `X-Request-ID` (UUID v4) enforced and mirrored into logs and error bodies.
- Prometheus metrics at `/metrics` (`RED` metrics: request rate, errors, latency).
- Errors standardized to ErrorContract (see Appendix).
- No `print()` — use `logger` with `request_id` included.

---

## 6. DB & State (SQLite)
- DB access via `db: sqlite3.Connection = Depends(get_db)` (yield, per-request).
- PRAGMA only in `get_db` (`foreign_keys=ON`, `journal_mode=WAL`).
- No global connections or DB-init in handlers; migrations at startup.

---

## 7. Rate Limiting & Throttling
- Default: 60 req/min per API-Key; `ai` category: 10 req/min.
- Measured per API-Key; tightest limit applies.
- 429 must use ErrorContract with `error_code="RATE_LIMITED"` and `Retry-After` header (seconds).

---

## 8. Testing & CI
- Tests required per resource: happy path, validation, auth, rate-limit, error-contracts, request-id persistence.
- Siehe `TESTING.md` für detaillierte Unit-Test-Richtlinien, Patterns und Beispiele.
- CI pipeline: Lint → Unit Tests → Contract Tests (Schemathesis) → Integration.
- Contract tests validate OpenAPI vs implementations and against live endpoints when possible.

---

## 9. Tooling, Manifest & Governance
- Provide `manifest.yaml` (machine-readable) and a `manifest.schema.yaml` for validation.
- Lockfiles (`uv.lock` / `poetry.lock`) must be checked in.
- Pre-commit hooks: ruff, black, isort, pytest.
- PR Template & CODEOWNERS enforce owner approvals and checklist (Tests, Manifest update, Changelog).

Beispiel `manifest.yaml` (short):
```yaml
version: 1
name: modular-home-worker-api
api_prefix: /api/v1
rate_limits:
  default_per_min: 60
  overrides:
    ai: 10
categories:
  - smarthome
  - ai
``` 

---

## 10. Appendix: Contracts, Examples & Templates

### Error Contract (JSON)
```json
{
  "status": "error",
  "error_code": "DEVICE_OFFLINE",
  "message": "User-friendly text",
  "request_id": "uuid-v4-string"
}
```

### Example Reference Router (Light)
```python
# see Reference Module in repository for full example
```

### Suggested Files to Add
- `manifest.yaml` + `manifest.schema.yaml`
- `schemas/accepted_response.py`, `schemas/error_response.py`
- `.github/workflows/contract-tests.yml`
- `PULL_REQUEST_TEMPLATE.md`, `CODEOWNERS`
- `DOCUMENTATION.md` + `docs/` (Endpoint pages, mkdocs config)
---

## Änderungsprotokoll
- 1.0 — 2026-02-07 — Restructured, added Quick Start, TL;DR, Tooling and Governance sections.

---

*Bei Bedarf lege ich die vorgeschlagenen Dateien an (manifest, schemas, CI jobs, PR templates).*

