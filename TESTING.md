# Unit-Test Richtlinien (TESTING.md)

Zweck: Detaillierte Richtlinien, Konventionen und Beispiele für Unit-Tests der API.

Kurz: Tests müssen klar, deterministisch, schnell und isoliert sein. Unit-Tests dürfen keine externen Netzwerke/Hardware ansprechen — externe Abhängigkeiten sind zu mocken.

1) Test-Typen
- Unit Tests: Isolierte Funktionen / Endpoints, fast, keine externen Calls.
- Integration Tests: Zusammenspiel von Komponenten (z. B. DB + Router) in einem echten oder leichtgewichtigen Umfeld.
- Contract Tests: Vergleichen OpenAPI-Spec mit Implementierung (Schemathesis).
- End-to-End (optionell): vollständiger Stack (nur in separatem Stage/CI job).

2) Test-Organisation & Naming
- Struktur: `tests/unit/`, `tests/integration/`, `tests/contracts/`.
- Dateien: `test_<resource>_*.py` (z. B. `test_light_state.py`).
- Funktionen: `def test_<action>_<expected_result>():` (z. B. `test_set_light_state_success_returns_200`).

3) Fixtures & Dependencies
- Verwende `pytest`-Fixtures für App/Client/DB: z. B. `app`, `client`, `db_session`, `api_key`.
- Override-Patterns: Nutze `app.dependency_overrides` um `get_db` oder `verify_api_key` im Test zu ersetzen.
- DB: Verwende temporäre SQLite (`sqlite:///:memory:`) oder eine Test-Datei; Cleanup per fixture (yield).

Beispiel-Db-Fixture:
```python
import sqlite3
import pytest
from fastapi.testclient import TestClient
from main import app

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def test_db(tmp_path):
    path = tmp_path / "test.db"
    conn = sqlite3.connect(path)
    try:
        yield conn
    finally:
        conn.close()
```

4) Testing von FastAPI Endpoints
- Sync endpoints (`def`) → TestClient (fastapi.testclient.TestClient).
- Async endpoints (`async def`) → `httpx.AsyncClient` in pytest-asyncio (oder use TestClient which runs the ASGI app).
- Prüfe `response_model`-Konformität via `pydantic.parse_obj_as` falls notwendig.

Beispiel: Test für `set_light_state` (Erfolgsfall + Fehlerfall)
```python
def test_set_light_state_success(client, monkeypatch):
    # Arrange: mock Hardware/Service
    monkeypatch.setattr("modules.smarthome.light.perform_hw_cmd", lambda *a, **k: True)

    # Act
    r = client.put("/api/v1/smarthome/light/state", json={"power": "ON", "brightness": 80})

    # Assert
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "success"
```

Fehlerfall (Device Offline / AppError)
```python
def test_set_light_state_device_offline_returns_503_and_error_contract(client, monkeypatch):
    def raise_conn(*a, **k):
        raise ConnectionError("timeout")
    monkeypatch.setattr("modules.smarthome.light.perform_hw_cmd", raise_conn)

    r = client.put("/api/v1/smarthome/light/state", json={"power": "ON", "brightness": 80})
    assert r.status_code == 503
    body = r.json()
    assert body["status"] == "error"
    assert body["error_code"] == "DEVICE_OFFLINE"
    assert "request_id" in body
```

5) Observability & Error Contract Tests
- Prüfe, dass `X-Request-ID` im Response-Header gesetzt ist und bei Fehlern im Body wieder auftaucht.
- Validiere Error-Contract-Felder `status`, `error_code`, `message`, `request_id`.

6) Rate Limit Tests
- Simuliere Mehrfach-Anfragen und prüfe, dass ab Limit `429` kommt.
- Prüfe `Retry-After` Header ist Integer und `error_code == "RATE_LIMITED"`.

7) Mocking & Isolation
- Mocke HTTP/DB/Hardware-Clients mit `monkeypatch` oder `pytest-mock`.
- Verwende `responses`/`respx` für HTTP mocks (requests / httpx).

8) Tests gegen OpenAPI/Schema
- Nutze Schemathesis für Contract-Tests in CI (`schemathesis run openapi.yaml`).
- Füge einen smoke-test: lade `openapi.yaml` und validiere, dass wichtige Models (`AcceptedResponse`, `ErrorResponse`) existieren.

9) Quality Gates & CI
- Coverage: Ziel >= 80% (pro Service/Module individuelle Ziele möglich).
- Füge Tests als required checks in CI: Lint → Unit Tests (pytest) → Contract Tests.

10) Best Practices / Checks
- Keine `sleep()` in Unit-Tests; keine langsamen Netzwerke.
- Tests deterministisch: seed random/faker.
- Keep fixtures small & focused.
- Test-Names beschreiben Verhalten, nicht Implementation.

11) Beispiele für CI Job (kurz)
```yaml
name: Unit Tests
on: [push, pull_request]
jobs:
  tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install deps
        run: pip install -r requirements-dev.txt
      - name: Run tests
        run: pytest -q --maxfail=1 --disable-warnings
      - name: Upload coverage
        run: coverage xml -o coverage.xml
```

---

Appendix: Beispiel-Files
- `tests/unit/test_light_state.py` (siehe Beispiele oben)
- `tests/integration/test_customers_crud.py`

---

Hilfe benötigt? Ich kann Beispiel-Fixtures für `db`, `client`, `rate_limiter` erstellen und ein `tests/unit/test_light_state.py`-Beispielfile anlegen — was möchtest du zuerst?