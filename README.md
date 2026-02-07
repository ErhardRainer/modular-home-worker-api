# Modular Home Worker API 🏡

**Kurz:** Diese Repository enthält einen kleinen, modularen HTTP-Service (FastAPI), der System-Utilities bereitstellt — aktuell einen Endpoint zum Abfragen der **aktuellen Serverzeit**. Das Projekt ist als Beispiel für saubere API-Architektur, Testbarkeit und dokumentationsgetriebene Entwicklung aufgebaut.

---

## 🚀 Wozu ist dieses Tool gut?
- Liefert stabil und auditierbar kleine API-Services für Smart-Home / Worker-Funktionen.
- Fokus auf saubere Struktur (module-per-resource), eindeutige Fehler-/Response-Contracts und einfache Erweiterbarkeit.
- Beispiel-Feature: `GET /api/v1/time` — gibt UTC + Server-Lokalzeit und `X-Request-ID` zurück.


## ✳️ Hauptfunktionen (What the tool can do)
- GET /api/v1/time: aktuelle Serverzeit (UTC und Lokalzeit) mit `request_id` ✅
- Manifest-konforme Architektur (siehe `manifest.md`) ✅
- Automatisch generierbare OpenAPI-Spezifikation (`scripts/generate_openapi.py`) ✅
- MkDocs-basierte HTML-Dokumentation mit CI-Deployment zu GitHub Pages ✅
- Tests (pytest + httpx) für Kernfunktionen und Request-ID-Handling ✅

---

## 🧭 Warum so implementiert? — Architektur & Designentscheidungen
- **FastAPI**: Schnelle Entwicklung, automatische OpenAPI-Generierung und gutes Typing mit Pydantic.
- **Modulare Struktur**: Ressourcen leben unter `modules/<category>/<resource>.py` (kein side-effect beim Import).
- **Manifest-konform**: Alle Endpoints unter `/api/v1`, Pydantic v2 `response_model`, `X-Request-ID`-Handling und Error-Contract (siehe `manifest.md`).
- **Tests & Docs as Code**: Tests sind verpflichtend, OpenAPI wird in CI erzeugt und die Docs auf GitHub Pages deployed.
- **Observability-Ready**: `X-Request-ID` wird durch Middleware / Dependency validiert und in Responses gespiegelt — ideal für Tracing/Logs.

---

## 📁 Projektstruktur (Auszug)

```
/ (repo root)
├─ README.md
├─ manifest.md
├─ DOCUMENTATION.md
├─ pyproject.toml
├─ modules/
│  └─ system/time.py
├─ schemas/
│  └─ time_response.py
├─ tests/
│  └─ test_time.py
├─ docs/
│  └─ endpoints/system/time.md
├─ scripts/generate_openapi.py
└─ .github/workflows/docs.yml
```

---

## ⚡ Schnellstart (Entwicklung)

1. Virtuelle Umgebung (Windows PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\activate
```

2. Abhängigkeiten (Poetry oder pip):

- Mit Poetry:

```bash
poetry install
```

- Oder mit Pip (dev-Dependencies separat für Docs):

```bash
pip install -r requirements-dev.txt
pip install fastapi uvicorn pydantic pytest httpx
```

3. Server starten (Entwicklung):

```bash
uvicorn main:app --reload --port 8000
```

4. Endpoint testen (Beispiel):

```bash
curl -i http://127.0.0.1:8000/api/v1/time
```

Antwort (Beispiel):

```json
{
  "utc": "2026-02-07T12:34:56.789012+00:00",
  "server_time": "2026-02-07T13:34:56.789012+01:00",
  "timezone": "CET",
  "request_id": "<uuid-v4>"
}
```

---

## 📚 Dokumentation & OpenAPI
- OpenAPI generieren: `python scripts/generate_openapi.py` → erzeugt `openapi.yaml` im Repo-Root.
- Lokale HTML-Doku (MkDocs):

```bash
pip install -r requirements-dev.txt
mkdocs serve
```
- CI: `.github/workflows/docs.yml` generiert `openapi.yaml`, baut die Docs und deployed sie zu GitHub Pages.

---

## ✅ Tests & Qualitätssicherung
- Tests laufen mit `pytest`:

```bash
pytest -q
```

- Enthaltene Tests: glücklicher Pfad, `X-Request-ID` valid/invalid Verhalten.
- Empfohlen: CI-Checks (Lint → Tests → Docs → Contract-Tests / Schemathesis) gemäß `manifest.md`.

---

## 🔒 Sicherheit & Betrieb
- Config via Env (Pydantic BaseSettings empfohlen) — keine Secrets im Repository.
- API-Key Auth kann als Dependency ergänzt werden; aktuell nicht aktiv für Time-Endpoint.
- Rate-Limiting: noch nicht vollständig implementiert (Manifest fordert 60/min global, 10/min für `ai` category). Roadmap weiter unten.

---

## 🛠️ Roadmap & To-dos
- Redis-basierter Rate-Limiter + Tests ✅
- Prometheus metrics endpoint `/metrics` & structured logging with `request_id` ✅
- CI-Schema-Tests (Schemathesis) & contract testing ✅
- Optional: Dockerfile, Deployment manifests (K8s/Helm) 🔧

### Docker / Local-compose
Ein Dockerfile und `docker-compose.yml` sind vorhanden, um die App zusammen mit Redis lokal zu starten.

Starten:

```bash
docker compose up --build
```

Die App ist dann auf `http://localhost:8000` erreichbar und verwendet Redis unter `redis:6379` für Rate-Limiting.

Hinweis: `REDIS_URL` kann via Env überschrieben werden. Wenn kein Redis konfiguriert ist, arbeitet die App ohne Rate-Limits (fail-open, um Verfügbarkeit zu gewährleisten).

---

## 🤝 Mitwirken / Contributing
- Fork → Branch → PR. Bitte: Tests aktualisieren, `openapi.yaml` & `docs/` anpassen wenn API-Contracts geändert werden.
- Verwende `manifest.md` als Referenz für Architektur- und Qualitätsanforderungen.

---

## ℹ️ Kontakt
Bei Fragen: team@modular-home.local

---

## 📝 Lizenz
(Ergänze eine passende Lizenzdatei, z. B. `LICENSE`.)

---

Danke fürs Anschauen! Wenn du möchtest, kann ich jetzt noch eine `Dockerfile`-Vorlage hinzufügen oder den Redis-Rate-Limiter implementieren. 💡
