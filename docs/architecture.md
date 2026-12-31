# Architecture

GrantEd is a **modular monolith**: one FastAPI application, deployed as one container, with internal modules that have clear boundaries. There are no microservices.

```mermaid
flowchart LR
    subgraph students["A student's request"]
        browser["Browser<br/>(React; holds the answers)"] -->|HTTPS| caddy["Caddy<br/>(front door)"]
        caddy --> site["Built website"]
        caddy -->|/api| api["FastAPI"]
        api --> engine["Eligibility engine<br/>(pure Python)"]
        api -->|read-only| db[("PostgreSQL")]
    end
    subgraph research["How a fact gets in"]
        pages["Official pages"] -->|read twice by Claude| yaml["research/*.yaml in Git"]
        pages -->|daily source check| issue["GitHub issue"] --> yaml
        yaml -->|pull request and CI| main["main"]
    end
    main -->|load_research.py| db
```

## Two paths through the system

**Runtime path (students)**

```
Browser (React) → Caddy (HTTPS) → FastAPI → eligibility engine
                                       ↓
                                  PostgreSQL (all merged versions; public routes return published only)
```

Answers stay in the browser and in the request. The API never stores them (ADR 0001). The tab keeps a copy so that a reload loses nothing, and the device keeps one for 30 days only if the student asks (ADR 0012). Its database transactions are read-only, so PostgreSQL itself refuses a write, and in the containers the API signs in as a user that can only read. No answer is ever part of a query.

While developing, `GRANTED_PREVIEW_VERIFIED=true` also shows verified records that aren't published yet, marked `published: false`. In production, the app refuses to start with it on.

**Research path (scheme data)**

```
Source checker (daily GitHub Action) → opens or updates one issue
  → Claude edits research/*.yaml, checks sources twice (≥ 24 h apart)
  → pull request + CI validation → Claude sets `verified` with written judgements (ADR 0010)
  → merge → load_research.py seeds PostgreSQL
```

Nothing reaches the database without a merged PR (ADR 0002). Merging is not verification (ADR 0004). Claude verifies, and only `published` versions reach students, which needs the owner's go-ahead (ADRs 0006, 0010).

Only the Republic of Ireland's schemes are shown for now. `app/core/coverage.py` says so, and the one query that finds schemes reads it (ADR 0011).

## Dependency rule inside the backend

```
api/v1  →  module services  →  eligibility (pure)  
                            →  module repositories → database
```

- `app/eligibility/` imports nothing else from `app/`. No database, no HTTP, no clock.
- Routes contain no business logic. They validate input with Pydantic, call a service and return a schema.
- Repositories contain queries only.

A test (`tests/unit/test_architecture.py`) reads every import and fails if a file breaks these rules, or if two modules depend on each other.

## The API

| Request | What it gives |
| --- | --- |
| `GET /api/v1/schemes` | Every published scheme, what it's worth, and the colleges and levels it may fit. Filters: `jurisdiction`, `category` |
| `GET /api/v1/schemes/{scheme_id}` | One scheme: amounts, dates, rules in plain English and sources |
| `POST /api/v1/eligibility/questions` | The questions still worth asking, given the answers so far |
| `POST /api/v1/eligibility/evaluate` | Explained results for a set of answers |
| `GET /api/v1/admin/review` | For the admin page: every record's status, published or not, and the official pages that changed. Caddy asks for a password |
| `GET /api/v1/health` | Whether the process is up |

A running API describes itself at `/docs`, where each request can be tried. The website's types are generated from the same description (`frontend/openapi.json`), so the two can't drift apart without CI noticing.

## One request, end to end

`POST /api/v1/eligibility/evaluate`, from answers to results:

Before the first question, the website shows what happens to the answers, and waits for the student to press the button.

1. **Middleware** starts a timer. It will log the method, the handler, the status and the time, and nothing the student sent.
2. **Pydantic** checks the answers against the question list in `profile/fields.py`. A wrong type, an unknown question or a value that isn't allowed gets a 422, which never repeats the answer. An answer about disability is refused unless the student's consent comes with it.
3. **The route** opens a read-only database session, and asks for the settings and today's date in Ireland, then calls the assessment service.
4. **The service** gets the visible rules, the college facts and the sources. They're kept in memory (`core/memory.py`) and read from the database only after a new load. No query contains an answer, and no answer is kept.
5. **The engine** judges each rule tree: TRUE, FALSE or UNKNOWN, with a reason for every condition.
6. **The service** turns that into a group, a mark for each line of the rule, the questions still worth asking, and what's left to check with the provider.
7. **The response** is sent and the answers are gone. Nothing was stored.

## How the next question is chosen

The website asks `POST /api/v1/eligibility/questions` after every answer. The engine judges the rules with the answers so far, and only the questions that could still change a result come back, in the order set by `profile/questionnaire.py`. Someone who doesn't rent is never asked about a landlord, and no code says so: it falls out of the rules. The reply also names any earlier answer that no longer applies, for a student who goes back and changes one.

The cost is a request for each answer instead of one at the end. The alternative was a copy of the logic in the browser, which could disagree with the rules.

## How the list knows which college a scheme is for

`GET /api/v1/schemes` says which colleges and study levels each scheme may fit. Nobody recorded that by hand: the engine judges each rule with only that one answer. If the rule is already FALSE, the scheme is ruled out. If it's UNKNOWN, it stays. So the filter can't disagree with the rules, and it never hides a scheme because something isn't known.

The website does the filtering itself, so a student's college isn't sent to the API while they browse.

## The admin page

`/admin` shows what still needs a person: records that aren't verified, and official pages that changed. It's worked out from the tables, and nothing on it can be changed: that's done in `research/`, through a pull request (ADRs 0002 and 0007).

Caddy asks for a password for the page and its data. It stays locked until someone sets one (`docs/deployment.md`). Only `app/review/` may read unpublished records, and only the admin route may use it, which a test checks.

## The containers

`docker compose up --build` starts all of it, on a laptop, in CI and on the server, which adds `infrastructure/compose.server.yml`:

| Container | What it does |
| --- | --- |
| `db` | PostgreSQL 16. Its data is in a volume, so it outlives the container. It has no open port |
| `load` | Creates the tables, loads the research, then stops. It runs on every start |
| `api` | FastAPI. It starts only if `load` succeeded |
| `web` | Caddy: the built website, and `/api` passed to the API. The only one a browser can reach |

- **Caddy limits what can go wrong at the edge.** It refuses a request over 64 KB, lets the browser load only GrantEd's own files (a Content Security Policy), and keeps no access log. If a request fails, it logs the failure without the request, because that holds an IP address.
- **The API never has the owner's database password.** Only `load` does. It makes a second user that can read the tables and nothing else (`scripts/make_reader.py`), so a stranger who got into the API couldn't change or delete a record.
- **A stranger who got into the API or Caddy container couldn't change its files.** Both are read-only, with almost no system privileges, and the API doesn't run as root.
- **No Redis container,** although the blueprint lists one (ADR 0003).

## Eligibility engine in one paragraph

A rule is a validated tree of `Group` (all / any / not), `Condition` (field, operator, value, source) and `Manual` (a provider decision) nodes. Evaluation uses Kleene three-valued logic: a missing answer gives UNKNOWN, and UNKNOWN never becomes TRUE. `evaluate(profile, rule, as_of)` is a pure function. The same inputs always give the same result, with an explanation for every condition. A `Manual` node is always UNKNOWN, and the engine reports whether a missing answer or a provider's decision is what's left (ADR 0008).

_Full details: `docs/database.md` (tables and constraints), `docs/fields.md` (every field a rule may use) and `docs/eligibility-engine.md` (logic, rule format, results)._
