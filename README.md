# GrantEd

More than grants. Student financial support discovery and eligibility guidance platform for all third-level students in Ireland.

Students in the Republic of Ireland and Northern Ireland can get grants, loans, tax credits, hardship funds and scholarships, but the rules are spread across dozens of official sites. GrantEd asks a few short questions, then shows which schemes may fit, **why**, and the official source behind each rule. It's free, needs no account, and never makes an official decision.

## Status

In development. Planned end of v1.0: 14 February 2027.

| Part | Status |
| --- | --- |
| Research records | 15 schemes recorded (16 yearly versions), checked by CI. 13 versions verified by Claude, none published yet |
| Database | Designed |
| Eligibility engine | Designed. The three-valued logic is implemented and tested |
| API | Started: a tested health check. The scheme and eligibility routes are designed |
| Website | Not started |
| Deployment | Designed |

Designed ≠ implemented ≠ tested ≠ verified ≠ deployed. Day-to-day detail is in [docs/progress.md](docs/progress.md).

## How it works

- **Rules are data, not code or AI.** Each scheme's rules are a checked tree of conditions. A plain Python function evaluates them, and no AI model decides eligibility.
- **"Don't know" is a real answer.** A skipped question gives UNKNOWN, never a yes.
- **Every fact has a source.** Each condition, amount and date carries a link and a quote from an official page, and every record is read against those pages twice, at least a day apart, before it counts as verified. An AI assistant (Claude) does that checking, so "verified" means "matches the official page", not "confirmed by the provider". Always check the linked source before you apply.
- **Answers are never stored.** They exist only in the browser and in the request.

Built with Python, FastAPI, PostgreSQL and React, as one deployable app.

## Run the checks

You need Python 3.12 or later.

```bash
cd backend && python3 -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]"
```

```bash
pytest
```

```bash
python scripts/validate_research.py
```

## Run the API

From `backend/`, in the same virtual environment. It only has a health check so far, at http://127.0.0.1:8000/api/v1/health.

```bash
GRANTED_ENVIRONMENT=development uvicorn app.main:create_app --factory --reload
```

## Find your way around

- [Architecture](docs/architecture.md) and [decisions](docs/decisions/README.md)
- [Eligibility engine](docs/eligibility-engine.md), [database](docs/database.md) and [question fields](docs/fields.md)
- [Research data and its rules](research/README.md)
- [Repository structure](docs/repository-structure.md)
