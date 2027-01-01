# GrantEd

More than grants. Student financial support discovery and eligibility guidance for third-level students in the Republic of Ireland.

Students in the Republic of Ireland can get grants, tax credits, hardship funds and scholarships, but the rules are spread across dozens of official sites. GrantEd asks a few short questions, then shows which schemes may fit, **why**, and the official source behind each rule. It's free, needs no account, and never makes an official decision. Northern Ireland is researched and built too, but it opens later ([ADR 0011](docs/decisions/0011-republic-of-ireland-first.md)).

![The home page: "See what support fits you, and what to do next."](docs/images/home.jpg)

| One question at a time, chosen by the rules | Every requirement opens to the official words behind it |
| --- | --- |
| ![A question about what the student studies, beside a count of the schemes that are still possible](docs/images/question.jpg) | ![A scheme's page, with a requirement opened to show its quote and source](docs/images/scheme.jpg) |

## Status

In development. Planned end of v1.0: 14 February 2027. It's online as a demo behind a password, and isn't open to students yet ([ADR 0014](docs/decisions/0014-portfolio-piece-first.md)). The pictures above show it, and anyone can [run it themselves](#run-everything-with-docker).

| Part | Status |
| --- | --- |
| Research records | 132 schemes recorded (133 yearly versions), checked by CI. 130 versions verified by Claude, none published yet |
| Database | 12 tables, filled from the research records by a tested loader |
| Eligibility engine | Implemented and tested against every recorded rule |
| API | Implemented and tested: browse the schemes, get the next question, or send answers and get explained results |
| Website | Implemented and tested: a home page, the questionnaire, explained results, and a searchable list with a page for each scheme. Checked by keyboard and with one screen reader, and tested end to end in a real browser |
| Source checker | Implemented and tested. Reads the official pages again every day, and lists what changed in a GitHub issue |
| Deployment | Deployed on one AWS server, behind a password (1 January 2027). The checks on the real server aren't finished |

Designed ≠ implemented ≠ tested ≠ verified ≠ deployed. Day-to-day detail is in [docs/progress.md](docs/progress.md).

## How it works

- **Rules are data, not code or AI.** Each scheme's rules are a checked tree of conditions. A plain Python function evaluates them, and no AI model decides eligibility.
- **"Don't know" is a real answer.** A skipped question gives UNKNOWN, never a yes.
- **Every fact has a source.** Each condition, amount and date carries a link and a quote from an official page, and every record is read against those pages twice, at least a day apart, before it counts as verified. An AI assistant (Claude) does that checking, so "verified" means "matches the official page", not "confirmed by the provider". Always check the linked source before you apply.
- **We never store answers.** They exist only in the student's browser and in the request.

Built with Python, FastAPI, PostgreSQL and React, as one deployable app.

## Run everything with Docker

The quickest way to see GrantEd. You need [Docker Desktop](https://www.docker.com/products/docker-desktop/), open and running, and nothing else. From the root of the repository:

```bash
docker compose up --build
```

The first time takes a few minutes. When the lines stop moving, open http://localhost:8080. Press Ctrl+C to stop it.

This starts a database, loads the research, and runs the API and the website behind [Caddy](https://caddyserver.com), as in production. No scheme is published yet, so it shows the verified ones as a preview. After a `git pull`, run the same command again.

To change the code and see it at once, run the API and the website yourself, as below.

## Run the checks

You need Python 3.12 or later.

On Windows, in Git Bash:

```bash
cd backend && python -m venv .venv && source .venv/Scripts/activate && pip install -e ".[dev]"
```

On Mac or Linux:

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

You need Docker, or your own PostgreSQL 16. Start a database that only your computer can reach:

```bash
docker run --name granted-db -e POSTGRES_PASSWORD=local-only -p 127.0.0.1:5432:5432 -d postgres:16
```

Then, from `backend/` in the same virtual environment, tell GrantEd where it is:

```bash
export GRANTED_ENVIRONMENT=development GRANTED_DATABASE_URL=postgresql+psycopg://postgres:local-only@localhost:5432/postgres
```

Create the tables:

```bash
alembic upgrade head
```

Fill them with the research. Run this again whenever `research/` changes:

```bash
python -m scripts.load_research
```

No scheme is published yet, so there would be no questions and no results. While developing, you can preview the verified ones:

```bash
export GRANTED_PREVIEW_VERIFIED=true
```

Start the API, then open http://127.0.0.1:8000/docs. Under `POST /api/v1/eligibility/evaluate`, choose "Try it out" and send some answers.

```bash
uvicorn app.main:create_app --factory --reload
```

## Run the website

You need [Node.js](https://nodejs.org) (the LTS version). Leave the API running, open a second terminal, and from `frontend/` run:

```bash
npm ci
```

```bash
npm run dev
```

Then open http://localhost:5173. There's more in [frontend/README.md](frontend/README.md).

## Run the database tests

`pytest` skips the database tests until you point it at a server too:

```bash
export GRANTED_TEST_DATABASE_URL=$GRANTED_DATABASE_URL
```

## Find your way around

- [Architecture](docs/architecture.md) and [decisions](docs/decisions/README.md)
- [Eligibility engine](docs/eligibility-engine.md), [database](docs/database.md) and [question fields](docs/fields.md)
- [Security and privacy](docs/security-and-privacy.md), with the evidence for each claim, a [legal and privacy assessment](docs/compliance.md), and a [launch checklist](docs/launch-checklist.md)
- [Interview questions](docs/interview.md), with short answers and a 5-minute demo
- [How to test with students](docs/student-test.md)
- [After v1.0](docs/next-version.md): weak spots, what could come next, and lessons
- [Research data and its rules](research/README.md)
- [Repository structure](docs/repository-structure.md)

## Licence

GrantEd's code, documents and research records are under the [MIT licence](LICENSE): use, change and share them, as long as the licence text stays with them. They come with no warranty. The rules, amounts and dates change every year, so check a copy against the official pages before anyone relies on it.

The licence covers only what was made for GrantEd. It doesn't cover:

- **Quotes from official pages** in `research/`, which belong to the bodies that published them
- **GrantEd's name and logo.** Please give your version its own
- **Other people's work,** which keeps its own licence: the [photos](frontend/src/assets/photos/README.md) (CC0), the Geologica font (SIL Open Font License) and the packages
