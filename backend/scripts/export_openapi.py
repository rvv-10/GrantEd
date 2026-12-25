"""Write the API's description to frontend/openapi.json, for the website's TypeScript types.

Usage, from backend/:  python -m scripts.export_openapi
Then, from frontend/:  npm run types
It needs no database and no settings. A test fails if the file is out of date.
"""

import json
from pathlib import Path

from app.core.settings import Environment, Settings
from app.main import create_app

PATH = Path(__file__).resolve().parents[2] / "frontend" / "openapi.json"


def describe() -> str:
    nowhere = "postgresql+psycopg://nobody@127.0.0.1:1/none"  # describing the API opens nothing
    app = create_app(Settings(environment=Environment.TEST, database_url=nowhere))
    return json.dumps(app.openapi(), indent=2, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    PATH.write_text(describe(), encoding="utf-8", newline="\n")
    print(f"Wrote {PATH.name}")
