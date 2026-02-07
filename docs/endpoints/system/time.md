# /system/time — GET /api/v1/time

Kurzbeschreibung: Liefert die aktuelle Serverzeit (UTC und lokale Serverzeit) zusammen mit `X-Request-ID`.

Request (curl):

```bash
curl -i http://localhost:8000/api/v1/time
```

Request mit `X-Request-ID`:

```bash
curl -i -H "X-Request-ID: <uuid-v4>" http://localhost:8000/api/v1/time
```

Success Response (200):

```json
{
  "utc": "2026-02-07T12:34:56.789012+00:00",
  "server_time": "2026-02-07T13:34:56.789012+01:00",
  "timezone": "CET",
  "request_id": "<uuid-v4>"
}
```

Errors:
- 400 — `INVALID_REQUEST_ID` (wenn `X-Request-ID` kein UUID4 ist) — Error Contract siehe `schemas/error_response.py`.

Weitere Hinweise:
- Path: `GET /api/v1/time`
- Tags: `system`
- Response model: `TimeResponse` (Pydantic v2) — wird im OpenAPI übernommen
- Rate-Limits: default applies (siehe `manifest.md`) — kein spezieller Override
