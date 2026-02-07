"""Generate openapi.yaml from FastAPI app and write to repo root."""
import yaml
from pathlib import Path

from main import app


def main():
    spec = app.openapi()
    p = Path(__file__).resolve().parents[1] / "openapi.yaml"
    with p.open("w", encoding="utf-8") as f:
        yaml.safe_dump(spec, f, sort_keys=False, allow_unicode=True)
    print(f"Wrote {p}")


if __name__ == "__main__":
    main()
