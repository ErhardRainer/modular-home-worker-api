# Docs — Local developer guide

Kurz: Anleitung, wie du die Dokumentation lokal generierst und das OpenAPI-Spec erstellst.

Generiere OpenAPI (schreibt `openapi.yaml` ins Repo-Root):

```bash
python scripts/generate_openapi.py
```

Docs lokal bauen (MkDocs):

```bash
pip install -r requirements-dev.txt  # oder poetry install
mkdocs build
mkdocs serve  # lokal testen
```

Hinweis: `openapi.yaml` wird in CI automatisch erzeugt und mit in die Doku genommen.
