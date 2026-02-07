# Manifest für die API-Entwicklung (Modular Home-Worker)

Dieses Dokument dient als verbindliche Richtlinie für KI-Agenten und Entwickler, um eine konsistente, modulare und skalierbare Architektur sicherzustellen.

## 1. Architektur-Prinzipien

### Globales API-Präfix & Versionierung
- **Zentrale Versionierung:** Alle Endpunkte liegen unter `/api/v1`. Registrierung der Router erfolgt ausschließlich in `main.py` (z. B. `app.include_router(router, prefix="/api/v1")`).
- **Modul-Präfixe:** In den Modul-Dateien wird die Versionierung nicht wiederholt. `router.prefix` entspricht exakt `/{category}/{resource}`.
- **Breaking Changes:** Änderungen am Response-Schema, der Semantik, den Pfaden/Methoden/Status-Codes oder den Auth-Anforderungen erzwingen eine Erhöhung der Major-Version (z. B. `/api/v2`).

### Modulare Verzeichnisstruktur (Strict)
Pfad-Schema:
`./modules/{category}/{resource}.py`

Regeln:
- **Struktur-Limitierung:** Es ist nur genau eine Ordner-Ebene unter `modules/` (die Kategorie) und nur Dateien direkt darunter (die Ressource) zulässig. Tiefere Verschachtelungen werden ignoriert.
- **Benennung:** Category-Ordnernamen und Tag-Namen sind strikt **lowercase** und entsprechen dem Regex: `[a-z0-9_]+`.
- **Kategorien:** Physische Verzeichnisse (z. B. `smarthome`) müssen eine `__init__.py` enthalten.
- **Ressourcen:** Einzelne `.py`-Dateien (z. B. `tv.py`).
- **Shared Logic:** Hilfsdateien innerhalb einer Kategorie müssen mit `_` beginnen (z. B. `_utils.py`) und werden vom Auto-Router ignoriert.

### API-Routing & Side-Effect Freedom
1. **Dynamic Discovery (deterministisch):**
   - Router werden alphabetisch nach `category/resource` geladen.
   - Gescannt werden ausschließlich `.py` Dateien **ohne** `_` Prefix **und nicht** `__init__.py`.
   - Es werden nur Module registriert, die ein Top-Level-Objekt `router` exportieren.
2. **Side-Effect Free Imports (Mandatory):**
   - Der Import eines Moduls darf **keine** Verbindungen öffnen (DB/HTTP/MQTT/TCP).
   - Der Import darf **keine** Hardware-Requests ausführen.
   - Der Import darf **keine** Background-Threads/Scheduler/Jobs starten.
   - **Umsetzung:** Initialisierung ausschließlich über FastAPI Startup/Shutdown Events oder Lazy-Initialization via Dependency Injection innerhalb der Endpunkte.
3. **Tags (Mandatory):** Jeder Router muss `tags=[category]` setzen (lowercase, exakt der Category-Name).

-----

## 2. Kategorien & Semantik

### smarthome / ai (Action/RPC-Style)
- `PUT`/`PATCH`: Zustandsänderungen (idempotent).
- `POST`: nicht-idempotente Aktionen oder generative/komplexe Berechnungen.

Beispiele:
- `PUT  /api/v1/smarthome/tv/power`
- `POST /api/v1/ai/vision/analyze`

### data / finance (REST-Style)
Ressourcen-orientierte CRUD-Endpunkte.

Beispiel `customers` (Kategorie: `data`):
- `GET    /api/v1/data/customers`
- `POST   /api/v1/data/customers`
- `GET    /api/v1/data/customers/{id}`
- `DELETE /api/v1/data/customers/{id}`

-----

## 3. Coding Standards (FastAPI & Pydantic)

### Pydantic-Version & Typisierung
- **Version (Mandatory):** Es wird **Pydantic v2** verwendet.
- **Strict Typing (Mandatory):** Zustände/Optionswerte ausschließlich über `Literal` oder `Enum` (keine freien Strings für Zustände).
- **Dokumentation (Mandatory):** Jedes Feld in Pydantic-Modellen **muss** `Field(description=..., examples=[...])` besitzen.
- **Flache Hierarchien (Standard):** Response-Modelle so flach wie möglich halten (n8n-Mapping).
- **Success-Contract (Mandatory):** Erfolgreiche Responses enthalten mindestens `status="success"` (im Response-Model abzubilden).

### Response-Models & Return-Policy (Mandatory)
- Alle **2xx Success-Responses mit Body** müssen über ein `response_model` definiert sein.
- **Return-Policy:** Endpoints müssen Pydantic-Model-Instanzen zurückgeben (kein `dict`), sofern ein `response_model` aktiv ist. Diese Policy gilt für Standard-JSON-Responses.
- **Ausnahmen:** `FileResponse`, `StreamingResponse`, `RedirectResponse` sind explizite Ausnahmen.
- **Status 204:** Nicht zulässig (jeder Request liefert eine Bestätigung im Body).
- **Status 202 (Accepted):** Muss ein dediziertes Pydantic-`response_model` verwenden (z. B. `AcceptedResponse` mit `status: Literal["accepted"]`, `job_id: str`, `poll_url: Optional[str]`).

### Sicherheit & Auth (Mandatory)
- **Router-Level Auth:** `dependencies=[Depends(verify_api_key)]` am Router-Objekt.
- **API-Key Header:** `verify_api_key` prüft ausschließlich `X-API-Key`.
- **Health-Checks:** Separater Router ohne Auth für Monitoring: `/api/v1/system/health`.

### Rate Limiting (Mandatory)
- **Standard:** 60 req/min pro API-Key (global).
- **Kategorie `ai`:** 10 req/min pro API-Key.
- **Präzedenz:** Gelten mehrere Limits gleichzeitig (z. B. global + category), greift immer das strengere Limit (deterministisch).
- **Messung:** Ausschließlich über den validierten API-Key-Identifier (nicht IP-basiert).
- **429 Response:** Muss den Error-Contract nutzen (`error_code="RATE_LIMITED"`).
- **Retry-After:** Muss als Integer in Sekunden im Header gesendet werden.

### Async vs. Blocking IO (Mandatory)
- Bei synchroner/blockierender IO (z. B. `sqlite3`, viele Device-SDKs) müssen Endpunkte als `def` (nicht `async def`) definiert werden, um den Event-Loop nicht zu blockieren.

### HTTP Status Codes (Standard)
- `200/201`: Erfolg / Created
- `202`: Accepted (Queued/Long-running)
- `400`: Bad Request (fachliche Validierung / Business Rules verletzt)
- `401/403`: Unauthorized / Forbidden
- `404`: Not Found
- `409`: Conflict
- `422`: Validation Error (Pydantic/Schema/Parsing)
- `429`: Too Many Requests (Rate Limiting)
- `500`: Internal Server Error
- `502/503/504`: Downstream/Service unavailable (z. B. Hardware/HTTP Gateway/Timeout)

### Outbound Calls (Timeouts & Retries) (Mandatory)
- **Timeouts:** Defaults `connect_timeout=2s`, `read_timeout=5s` (pro Call explizit setzen).
- **Retries:** Nur für idempotente Operationen (`GET`, `PUT`). Max. 2 Retries, exponential Backoff.
- **Retry-Regel:** Retries ausschließlich bei transienten Fehlern (Timeout, Connection Reset, HTTP 502/503/504). Niemals bei 4xx.
- **POST-Regel:** Keine automatischen Retries zulässig.

-----

## 4. Fehlerbehandlung, Tracing & Logging (Mandatory)

### Correlation ID (X-Request-ID) (Enforced)
- Jede Anfrage wird mit einer `X-Request-ID` verarbeitet.
- **Format:** UUID v4.
- **Format-Enforcement:** Falls ein Client keine gültige UUID v4 liefert, generiert die Middleware eine neue UUID v4.
- Die Middleware setzt **immer** den Response-Header `X-Request-ID`.
- Die `request_id` muss in Logs und (bei Fehlern) im Error-Body enthalten sein.

### Einheitlicher Error-Contract (Enforced)
Alle Fehler (4xx/5xx) müssen folgendem Schema entsprechen:

```json
{
  "status": "error",
  "error_code": "DEVICE_OFFLINE",
  "message": "User-friendly text",
  "request_id": "uuid-v4-string"
}
```
Regeln:

Validation-Errors (422): RequestValidationError wird global per Exception-Handler in den Error-Contract gemappt (error_code="VALIDATION_ERROR").

Statuscode-Preservation: Der ursprüngliche HTTP-Statuscode bleibt erhalten; nur der Body wird normiert.

Detail-Regel: Fehlertexte nach außen sind userfreundlich und enthalten keine internen Details (keine Tracebacks/Debug-Infos).

Error-Code Bestimmung (Enforced):

Explizite Codes werden ausschließlich über AppError(error_code, message, status_code) gesetzt.

Fehlt ein expliziter AppError, erfolgt ein deterministisches Mapping:

400 → BAD_REQUEST

401 → UNAUTHORIZED

403 → FORBIDDEN

404 → NOT_FOUND

409 → CONFLICT

422 → VALIDATION_ERROR

429 → RATE_LIMITED

502/503/504 → DOWNSTREAM_UNAVAILABLE

500 → INTERNAL_ERROR

Normliste (zulässige Codes): UNAUTHORIZED, FORBIDDEN, NOT_FOUND, CONFLICT, VALIDATION_ERROR, RATE_LIMITED, DEVICE_OFFLINE, DOWNSTREAM_UNAVAILABLE, BAD_REQUEST, INTERNAL_ERROR.

Logging (Enforced)
Verbot: Keine print() Statements.

Fehlerlogging: Exceptions werden mit logger.exception(...) geloggt (inkl. Stacktrace).

request_id Pflicht: request_id muss in jedem Log-Eintrag enthalten sein (Formatter/Filter/Adapter).

5. Datenbank & State (SQLite)
Access (Mandatory): DB-Zugriff ausschließlich über db: sqlite3.Connection = Depends(get_db).

Connection (Mandatory): Yield-Pattern (Per-Request); Verbindung wird zuverlässig geschlossen.

PRAGMAs (Mandatory, zentral): Werden ausschließlich in get_db gesetzt (Single Source of Truth):

PRAGMA foreign_keys = ON;

PRAGMA journal_mode = WAL;

Guardrail (Mandatory): Die Connection darf nie über den Request hinaus gespeichert oder weitergereicht werden (keine Globals, keine Background-Tasks ohne eigenes Connection-Management).

Migration (Mandatory): Keine CREATE TABLE/Schema-Erzeugung in Request-Handlern; Migration/Init zentral beim App-Start.

6. Testing-Pflicht (Mandatory)
Jede Ressource benötigt Tests für:

Happy Path (200/201).

Accepted Job (202 → Schema/response_model validieren, falls vorhanden).

Unauthorized/Forbidden (401/403).

Validation (422 → VALIDATION_ERROR Contract).

Rate Limit (429 → RATE_LIMITED, Retry-After Header).

Internal Error (500 → INTERNAL_ERROR Contract).

AppError Validierung (error_code Konsistenz).

Request-ID Persistenz (Response-Header X-Request-ID, und bei Fehlern request_id im Body).

7. Referenz-Modul (Best Practice)
import logging
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from typing import Literal
from auth import verify_api_key
from errors import AppError

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/smarthome/light",
    tags=["smarthome"],
    dependencies=[Depends(verify_api_key)]
)

class LightState(BaseModel):
    power: Literal["ON", "OFF"] = Field(..., description="Schaltzustand", examples=["ON"])
    brightness: int = Field(100, ge=0, le=100, description="Helligkeit in Prozent", examples=[80])

class ActionResponse(BaseModel):
    status: Literal["success"] = Field("success", description="Erfolgsstatus", examples=["success"])

@router.put("/state", response_model=ActionResponse, status_code=200)
def set_light_state(data: LightState) -> ActionResponse:
    """Ändert den Zustand der Beleuchtung via AppError Pattern."""
    try:
        # Hardware-Interaktion (mit Timeouts) hier integrieren
        return ActionResponse(status="success")
    except ConnectionError:
        logger.exception("Hardware-Fehler")
        raise AppError(
            error_code="DEVICE_OFFLINE",
            message="Licht-Controller nicht erreichbar",
            status_code=503
        )
