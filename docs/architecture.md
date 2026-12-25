# Architecture

GrantEd is a **modular monolith**: one FastAPI application, deployed as one container, with internal modules that have clear boundaries. There are no microservices.

## Two paths through the system

**Runtime path (students)**

```
Browser (React) → Caddy (HTTPS) → FastAPI → eligibility engine
                                       ↓
                                  PostgreSQL (all merged versions; public routes return published only)
```

Answers stay in the browser and in the request. The API never stores them (ADR 0001). Its database transactions are read-only, so PostgreSQL itself refuses a write, and no answer is ever part of a query.

While developing, `GRANTED_PREVIEW_VERIFIED=true` also shows verified records that aren't published yet, marked `published: false`. In production, the app refuses to start with it on.

**Research path (scheme data)**

```
Source checker (scheduled GitHub Action) → opens issue
  → Claude edits research/*.yaml, checks sources twice (≥ 24 h apart)
  → pull request + CI validation → Claude sets `verified` with written judgements (ADR 0010)
  → merge → load_research.py seeds PostgreSQL
```

Nothing reaches the database without a merged PR (ADR 0002). Merging is not verification (ADR 0004). Claude verifies, and only `published` versions reach students, which needs the owner's go-ahead (ADRs 0006, 0010).

## Dependency rule inside the backend

```
api/v1  →  module services  →  eligibility (pure)  
                            →  module repositories → database
```

- `app/eligibility/` imports nothing else from `app/`. No database, no HTTP, no clock.
- Routes contain no business logic. They validate input with Pydantic, call a service and return a schema.
- Repositories contain queries only.

## Eligibility engine in one paragraph

A rule is a validated tree of `Group` (all / any / not), `Condition` (field, operator, value, source) and `Manual` (a provider decision) nodes. Evaluation uses Kleene three-valued logic: a missing answer gives UNKNOWN, and UNKNOWN never becomes TRUE. `evaluate(profile, rule, as_of)` is a pure function. The same inputs always give the same result, with an explanation for every condition. A `Manual` node is always UNKNOWN, and the engine reports whether a missing answer or a provider's decision is what's left (ADR 0008).

_Full details: `docs/database.md` (tables and constraints), `docs/fields.md` (every field a rule may use) and `docs/eligibility-engine.md` (logic, rule format, results)._
