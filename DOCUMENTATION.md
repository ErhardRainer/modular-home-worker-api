# Dokumentationsrichtlinien (DOCUMENTATION.md)

Kurz: Dieses Dokument beschreibt, wie API- und Projektdokumentation im Repo organisiert, gepflegt und veröffentlicht wird. Ziel: konsistente, leicht auffindbare und wartbare Dokumentation.

## 1) Wo gehören Dokumente hin
- Menschen-lesbare Docs: `docs/` (Markdown, für GitHub Pages / MkDocs).  
- Einzelne Richtlinien/Policies: Root-Level `*.md` (z. B. `manifest.md`, `TESTING.md`, `DOCUMENTATION.md`).
- Beispiele & Snippets: `examples/` (cURL, HTTPie, minimal clients).
- OpenAPI Spec: `openapi.yaml` (auto-generiert bei CI / Startup für Releases).

## 2) Inhalt & Konventionen
- Jede public API-Route benötigt:
  - Kurzbeschreibung (1–2 Sätze)
  - Request-Beispiel (curl + JSON)
  - Response-Beispiel (inkl. Statuscode und `response_model`)
  - Auth & Rate-Limit Hinweise (wenn abweichend)
- Dokumentiere Pydantic-Modelle in den `schemas/`-Dateien mit `Field(description=..., examples=[...])` (wird in OpenAPI übernommen).
- Verwende eindeutige Tags in OpenAPI, die Category-Namen entsprechen (`smarthome`, `ai`, `data`, ...).

## 3) Format & Tools
- Markdown für Text-Dokumentation. Verwende kurze Abschnitte, Tabellen für Referenzen und Codeblocks für Beispiele.
- Für generierte API-Dokumentation empfehlen wir MkDocs + mkdocstrings oder ReDoc (OpenAPI).
- Automatisches Generieren von `openapi.yaml` aus FastAPI beim Deploy/Release (z. B. `uv run openapi > openapi.yaml`).

## 4) Docs-as-Code & CI
- Docs sind Teil des Repo: Änderungen an API-Contracten erfordern Update von `openapi.yaml` und `docs/` sowie Tests (Schemathesis).
- CI-Checks: bei PRs sicherstellen: Lint → Tests → docs-build (mkdocs build) → schemathesis.
- Deployment: GitHub Pages (mkdocs gh-deploy) oder ein Artefakt (docker image + static server) je nach Team-Policy.

## 5) Beispiele & Templates
- `docs/endpoints/<category>/<resource>.md` — Endpoint-Guide: Zweck, Beispiele, Errors, Tests-Links.
- `docs/README.md` — Kurzanleitung zum lokalen Start (how to generate openapi, build docs, start local docs server).

### Beispiel für Endpoint-Dokumentation (docs/endpoints/smarthome/light.md)
````markdown
# /smarthome/light

## PUT /api/v1/smarthome/light/state
Beschreibung: Setzt den Zustand der Lampe.

Request (curl):
```bash
curl -X PUT "http://localhost:8000/api/v1/smarthome/light/state" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $API_KEY" \
  -d '{"power": "ON", "brightness": 80}'
```

Success Response (200):
```json
{ "status": "success" }
```

Errors:
- 503 — `DEVICE_OFFLINE` (Error-Contract)
- 422 — `VALIDATION_ERROR`
````

## 6) Pflege und Governance
- PR-Template für Dokumentation: Wenn ein Endpoint geändert wird, immer `openapi.yaml` + passende `docs/` Seite aktualisieren.
- CODEOWNERS: Dokumentations-Owner für `docs/` und `schemas/` sind in PRs als Reviewer gelistet.

---

Wenn du möchtest, kann ich zusätzlich:
- eine `docs/` Ordnerstruktur mit Beispielseite `docs/endpoints/smarthome/light.md` anlegen,
- ein `mkdocs.yml` Template und eine GitHub Action für `docs build` hinzufügen.

Welche Option soll ich als Nächstes umsetzen? (1) `docs/` + Beispielseite, (2) `mkdocs.yml` + GitHub Action, (3) beides.