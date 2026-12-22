# ADR 0004: Record status model and explicit missing-value markers

- **Status:** Accepted (decision delegated to Claude by the project owner on 2026-12-22; open to veto in PR review)
- **Date:** 2026-12-22
- **Supersedes:** in ADR 0002, the line "a merged pull request is the verification step", and the line in `docs/architecture.md` that the database holds published data only
- **Revisit when:** the post-publication review flow is designed (Day 5, review findings B4/B5), or a web admin editor arrives (v1.1+)

## Context

The 22 Dec foundation review (finding B1) found six different status lists:

- blueprint §6.8 and §10.1
- the PDF's recommendation C3
- the ERD
- the spreadsheet's Schemes, Versions, Conditions and Amounts tabs

They mix three different questions into one field:

- how far the research has got
- whether students can see the record
- whether the scheme is open right now

There was also no rule for a field nobody has researched yet (finding D3). A blank cell could mean "not looked at yet", "looked, but the source is silent" or "forgot to fill in".

## Decision

### 1. Three independent dimensions, never one field

| Dimension | Stored on | Values | Who changes it |
| --- | --- | --- | --- |
| **Triage** (is this scheme on our list, and has work started?) | `research/inventory.yaml`, one entry per scheme | `discovered` → `researching` → `recorded` (a scheme folder exists), or `dropped` | Claude or the owner |
| **Verification** (how far the facts have been checked) | each version file, and `scheme_versions.verification_status` | `researching` → `awaiting_verification` → `verified` | Claude sets the first two; **only the owner sets `verified`** (ADR 0005) |
| **Publication** (can students see it?) | each version file, and `scheme_versions.publication_status` | `unpublished` → `published` → `archived` | The owner |
| **Timing** (is it open, closed or expired?) | **not stored.** It is derived from dates and `as_of` at request time (R8) | e.g. `opens_soon`, `open`, `closed` | Service layer |

A **scheme** (its permanent identity) has no stored workflow status, in the YAML or in the database. Whether it appears to students is derived: it appears if at least one of its versions is published.

**Invariants** (checked by the validator and by data-quality tests):

- `published` requires `verified`, at least one tier-1 source, and no unresolved blocking question.
- `verified` requires that no field anywhere in the version is `not_researched`, and that every `unknown` links to a question.
- Once a version is `published`, its file is frozen. The only edit allowed is `publication_status: published → archived`. A correction is a new version file.

### 2. Merging is not verification

Version files can be merged to `main` in any verification state. Verification is the owner changing `verification_status` to `verified` in a PR, after the checks in ADR 0005.

The seed script loads **every merged version** with its statuses. Public API routes return only `published` versions. The read-only admin view shows the rest as its review queue.

### 3. Missing values: four explicit markers, never a blank

Every required field in a Git record holds a real value or one of these markers:

| Marker | Meaning | Allowed when |
| --- | --- | --- |
| `not_researched` | Nobody has looked yet | Only while triage is open or the version is `researching`. Counting these measures remaining work. |
| `unknown` | Looked, but it could not be determined | Must have a question id in the record's `questions:` list, pointing at `research/questions.yaml` |
| `not_stated` | Looked: the official source simply doesn't publish it, e.g. a page with no date | Always. It's a final answer, so no question is needed. |
| `not_applicable` | The field doesn't apply, e.g. a closing date for a credit claimable all year | Always |

An empty, `null` or missing required field is **always invalid**. That way a typo or a forgotten field fails validation instead of looking like a deliberate "unknown".

Fields that are required only in some states don't count as missing when that state doesn't apply. For example, a question's `answer` is required only once its status is `resolved`.

The exact YAML encoding is finalised in `docs/database.md` on Day 5.

## Alternatives considered

1. **One status field, as in the blueprint and the spreadsheet.** Rejected. "Expired" goes stale overnight (R8). "Published + review required" can't be expressed. Filtering for students means listing allowed values instead of testing one column.
2. **A stored status on the scheme as well as on versions.** Rejected. Two stored statuses can disagree. A scheme's visibility follows from its versions.
3. **Merge = verification (ADR 0002 as written).** Rejected. Drafts could never reach `main`, so CI couldn't validate them early. The database's status columns would always say "verified", and the admin review queue would always be empty.
4. **Blank for "not researched" and `unknown` for everything else.** Rejected. Blanks can't be told apart from mistakes, and `unknown` would mix "still to do" with "the source doesn't say".

## Consequences

**Positive**

- Each field answers one question. Invariants are simple comparisons that a validator can check.
- Research progress can be measured: count `not_researched` and open questions.
- The ERD's `verification_status` and `publication_status` columns now have a defined purpose.

**Negative**

- Four markers to learn instead of one. Mitigation: the validator's error messages explain them.
- Post-publication review ("review required") still has no home. It's deliberately left for Day 5, because a published file can't be edited to record it.

## Follow-up

- [ ] Day 5: put these values and invariants into `docs/database.md`, and settle B4/B5 (where post-publication review lives, and who writes `change_events`, `review_tasks` and `audit_logs`).
- [ ] Week 2: enforce the invariants and markers in `backend/scripts/validate_research.py`, with tests.
