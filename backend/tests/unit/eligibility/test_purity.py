"""The engine's boundary: no app code, input/output, clock, randomness or dynamic execution."""

import ast
import sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[3] / "app" / "eligibility"
IMPURE = {
    "asyncio", "http", "io", "logging", "os", "pathlib", "random", "secrets", "shutil",
    "socket", "sqlite3", "subprocess", "time", "urllib", "uuid",
}  # fmt: skip
ALLOWED_PACKAGES = {"pydantic"}


def problems(source: str) -> list[str]:
    found = []
    for node in ast.walk(ast.parse(source)):
        names = []
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = ["app.eligibility" if node.level == 1 else node.module or "relative"]
        elif isinstance(node, ast.Name) and node.id in {"eval", "exec", "compile", "open", "print"}:
            found.append(f"uses {node.id}")
        elif isinstance(node, ast.Attribute) and node.attr in {"now", "today", "utcnow"}:
            found.append(f"reads the clock with {node.attr}")
        for name in names:
            top = name.split(".")[0]
            inside = name == "app.eligibility" or name.startswith("app.eligibility.")
            safe = top in ALLOWED_PACKAGES or (top in sys.stdlib_module_names and top not in IMPURE)
            if not (inside or safe):
                found.append(f"imports {name}")
    return found


def test_the_engine_is_pure() -> None:
    files = sorted(ENGINE.rglob("*.py"))
    assert files
    assert {f.name: p for f in files if (p := problems(f.read_text(encoding="utf-8")))} == {}


def test_the_check_itself_works() -> None:
    assert problems("from app.schemes import service") == ["imports app.schemes"]
    assert problems("import sqlalchemy") == ["imports sqlalchemy"]
    assert problems("import random") == ["imports random"]
    assert problems("eval('1')") == ["uses eval"]
    assert problems("date.today()") == ["reads the clock with today"]
    assert problems("from app.eligibility.truth import Truth\nfrom .truth import and3") == []
