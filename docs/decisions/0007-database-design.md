# ADR 0007: Database design: history from source checks, one evidence row per fact, and the plan's R4–R9

- **Status:** Accepted (owner approval, 2026-12-22)
- **Date:** 2026-12-22
- **Supersedes:** in ADR 0002, "change events and review tasks" as stored records. The admin page still shows both.
- **Revisit when:** accounts arrive (v1.1), or someone needs to record a review decision inside the app

## Context

The foundation plan had an ER diagram with 13 tables. Day 5 tested it against the real records (Rent Tax Credit 2026 and 2027, SFNI Student Contribution Loan 2026/27). Most of it fits. Some of it doesn't:

- `change_events`, `review_tasks` and `audit_logs` would be stored, but the database is a copy loaded from Git (ADR 0002), the source checker opens GitHub issues (ADR 0003), and v1.0 has no logged-in admin (ADR 0001). **Nothing would ever write to the last two.**
- One source page supports many facts, but the diagram linked a source to a version only once.
- Some real dates aren't stated, and one loan has four closing dates.

R4–R10 of the foundation plan were marked "Adopt" but never formally accepted (review finding A6).

## Decision

1. **`source_checks` replaces `change_events`, `review_tasks` and `audit_logs`.** It's loaded from the `checks` lists in `sources.yaml`. The review queue and change history are worked out from it, from `evidence` and from version statuses. When a check's hash differs from the one before, the entry must say `change: none_to_facts`, `facts_changed` or `under_review`.
2. **`evidence` replaces `version_sources`:** one row per quoted fact, with source, locator, quote and basis.
3. **`application_windows` holds dates per group of applicants.**
4. **Natural keys** (approved on Day 3): text ids for registers, scheme plus year for a version. The spreadsheet's `VER-`, `COND-` and `AMT-` ids are gone.
5. **One rule tree per claimant** in each version, and `paid_to: claimant` for tax credits (approved on Day 3).
6. **A missing value is NULL plus a reason** in `missing_values`, enforced by a CHECK (ADR 0004).
7. **One `year` column, one category list, no `courses` table.** Participation is recorded per scheme, not per year.
8. **R4–R9 of the foundation plan are accepted:** dated amounts (R4), a field registry (R5), income bands as intervals (R6), scheme relationships shown as card notes (R7), open/closed worked out from dates (R8), and Caddy for HTTPS (R9). R10, the calendar, was replaced by the 22 Dec re-baseline.
9. **The foundation PDF stays out of the repo.** `docs/database.md`, `docs/fields.md` and these ADRs take its place.

The full design is in `docs/database.md`: 12 tables, all of them loaded from `research/`.

## Alternatives considered

1. **Keep the three log tables, empty until v1.1.** Rejected. Empty tables look like a feature that doesn't exist, and their columns would be guesses.
2. **Let the source checker write to the database.** Rejected. The checker runs in GitHub Actions and would need production database access, and a second writer breaks "the database is a copy of Git".
3. **Keep evidence only inside the rule JSON.** Rejected. Finding every fact that cites a changed page would mean searching inside JSON, and nothing would stop a rule citing a source that doesn't exist.
4. **Store the word `not_stated` in text date columns.** Rejected. PostgreSQL could no longer compare or order the dates.

## Consequences

**Positive**

- Every table has one writer and a real use in v1.0.
- "This page changed: which facts are affected?" is one indexed query.
- NULL always has a stated reason.

**Negative**

- An admin can't record a decision in the app. They edit the YAML through a PR, as now.
- Evidence is stored twice, in the rule tree and in its own table. The loader writes both from the same YAML.
- `change` depends on whoever records the check being honest. The validator only makes sure it isn't left out.

## Follow-up

- [x] `docs/database.md`, `docs/fields.md`, `research/organisations.yaml`; records and validator updated.
- [ ] Week 2: SQLAlchemy models, Alembic migration, `load_research.py`, and the constraint tests as pytest.
- [ ] Week 5: the source checker reads `source_checks` history from `sources.yaml`.
