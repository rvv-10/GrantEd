"""Who may import whom inside app/ (docs/architecture.md). The engine's own, stricter check is in
tests/unit/eligibility/test_purity.py.
"""

import ast
from graphlib import TopologicalSorter
from pathlib import Path

APP = Path(__file__).resolve().parents[2] / "app"
MODULES = {"assessment", "institutions", "profile", "review", "schemes", "sources"}
WEB = {"fastapi", "starlette"}
DATABASE = {"sqlalchemy", "psycopg", "alembic"}

# For each kind of file: packages it may not use, and app code it may not use. `*` is any module.
FORBIDDEN = {
    "api": (DATABASE, {"*.models", "*.repository", "eligibility", "tables"}),
    "service": (WEB | DATABASE, {"api", "main", "tables"}),
    "repository": (WEB, {"api", "main", "eligibility", "*.service", "*.schemas"}),
    "models": (WEB, {"api", "main", "eligibility", "*.service", "*.schemas", "*.repository"}),
    "schemas": (WEB | DATABASE, {"api", "main", "*.service", "*.models", "*.repository"}),
    "fields": (WEB | DATABASE, {"api", "main", "*.service", "*.models", "*.repository"}),
    "core": (set(), {"api", "main", "eligibility", *MODULES}),
}
FORBIDDEN["questions"] = FORBIDDEN["service"]  # part of the assessment service
FORBIDDEN["questionnaire"] = FORBIDDEN["fields"]
# A route and a service pass the database session along, so they may name its type. Not `select`.
SESSION = "sqlalchemy.orm.Session"


def imports(source: str) -> set[str]:
    """Every import as a dotted name: `from app.schemes import service` is app.schemes.service."""
    found = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, "use full imports, so this check can read them"
            found |= {f"{node.module}.{alias.name}" for alias in node.names}
    return found


def kind_of(path: Path) -> str:
    top = path.relative_to(APP).parts[0]
    return top if top in ("api", "core") else path.stem


def problems(kind: str, source: str) -> list[str]:
    packages, code = FORBIDDEN[kind]
    found = []
    for name in sorted(imports(source)):
        top, *rest = name.split(".")
        if top in packages and not (name == SESSION and kind in ("api", "service", "questions")):
            found.append(name)
        if top in ("scripts", "tests"):
            found.append(name)
        if top == "app" and rest:
            layer = f"*.{rest[1]}" if len(rest) > 1 and rest[0] in MODULES else ""
            if rest[0] in code or layer in code:
                found.append(name)
    return found


def test_every_file_keeps_to_its_layer() -> None:
    checked = {}
    for path in sorted(APP.rglob("*.py")):
        relative = path.relative_to(APP)
        outside = relative.parts[0] == "eligibility" or len(relative.parts) == 1  # main, tables
        if outside or path.name == "__init__.py":
            continue
        kind = kind_of(path)
        assert kind in FORBIDDEN, f"{relative}: add this kind of file to FORBIDDEN"
        checked[str(relative)] = problems(kind, path.read_text(encoding="utf-8"))
    assert len(checked) > 20
    assert {name: found for name, found in checked.items() if found} == {}


def test_modules_never_depend_on_each_other_in_a_circle() -> None:
    needs: dict[str, set[str]] = {module: set() for module in MODULES}
    for module in MODULES:
        for path in (APP / module).rglob("*.py"):
            for name in imports(path.read_text(encoding="utf-8")):
                top, inside, *_ = [*name.split("."), ""]
                if top == "app" and inside in MODULES - {module}:
                    needs[module].add(inside)
    TopologicalSorter(needs).prepare()  # raises CycleError if there's a circle
    # `assessment` ties the others together. `review` reads records nobody has published, so a
    # student's request must never go through it.
    used = set().union(*needs.values())
    assert used.isdisjoint({"assessment", "review"})


def test_only_the_admin_route_shows_unpublished_records() -> None:
    users = {
        str(path.relative_to(APP))
        for path in APP.rglob("*.py")
        if path.parent.name != "review"
        and any(name.startswith("app.review") for name in imports(path.read_text("utf-8")))
    }
    assert users == {"api/v1/admin.py"}


def test_the_check_itself_works() -> None:
    assert problems("api", "from app.schemes import repository") == ["app.schemes.repository"]
    assert problems("api", "from app.eligibility.evaluate import evaluate") != []
    assert problems("api", "from sqlalchemy import select") == ["sqlalchemy.select"]
    assert problems("api", "from sqlalchemy.orm import Session") == []
    assert problems("service", "from sqlalchemy import text") == ["sqlalchemy.text"]
    assert problems("service", "from fastapi import HTTPException") == ["fastapi.HTTPException"]
    assert problems("service", "from app.schemes import repository") == []
    assert problems("repository", "from app.schemes import service") == ["app.schemes.service"]
    assert problems("core", "import app.schemes.models") == ["app.schemes.models"]
    assert problems("models", "from scripts import load_research") == ["scripts.load_research"]
