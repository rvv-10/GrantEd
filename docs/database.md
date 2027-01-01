# Database design

**Status: implemented and tested (Days 9–10, 25 Dec 2026).** The models are in each module's `models.py`, `backend/alembic/versions/` builds them, and `backend/scripts/load_research.py` fills them. A test fails if a table or column here and in the models differ. This document is the authority on columns (ADR 0007). The blueprint's §6.5 field list is the research checklist, not a column list.

## The idea in three sentences

- `scheme_versions` is the hub. Rules, amounts, deadlines and evidence all attach to one scheme in one year, so a new year never overwrites the last.
- The database is a **copy** of `research/`. Only `load_research.py` writes to it, and no route does (ADR 0002). In the containers, the API signs in as `granted_reader`, which can only read.
- No table holds student answers, accounts or assessments (ADR 0001).

## Diagram

```mermaid
erDiagram
    organisations ||--o{ schemes : runs
    organisations ||--o{ sources : publishes
    organisations ||--o| institutions : "is a"
    schemes ||--o{ scheme_versions : "one per year"
    schemes ||--o{ scheme_relationships : has
    schemes ||--o{ scheme_institutions : "offered at"
    institutions ||--o{ scheme_institutions : "takes part in"
    scheme_versions ||--o{ application_windows : has
    scheme_versions ||--o{ amount_schedule : pays
    scheme_versions ||--o{ eligibility_rules : "one per claimant"
    schemes ||--o{ evidence : "backed by"
    scheme_versions ||--o{ evidence : "backed by"
    sources ||--o{ evidence : supports
    sources ||--o{ source_checks : "checked in"
```

## Tables

PK = primary key. "→" = foreign key. Every column is required unless it says *nullable*, with two exceptions: columns that may have a missing value (NULL plus a reason, see below), and the `verified_*`, `recorded_by`, `owner_confirmation` and `published_on` columns, which stay NULL until that step happens.

| Table | Purpose | Key | Other columns |
| --- | --- | --- | --- |
| `organisations` | Who runs a scheme, publishes a source or is a college | `id` text (`ORG-REVENUE`) | `name` unique, `org_type`, `jurisdiction` |
| `schemes` | A scheme's permanent identity | `id` text (`SCH-ROI-RTC`) | `organisation_id` →, `name`, `description`, `category`, `benefit_type`, `discretionary`, `repayable` *nullable*, `jurisdiction`, `year_basis`, `official_url` |
| `scheme_versions` | One scheme in one year | `id` generated; **unique** (`scheme_id`, `year`) | `valid_from`, `valid_to`, `application_method`, `application_url`, `required_documents`, `closes_rule`, `late_applications`, `apply_early_note`, `other_funding_note` and `amounts_note` *all nullable*, `verification_status`, `publication_status`, `verified_on`, `verified_by`, `recorded_by`, `owner_confirmation`, `published_on`, `missing_values` |
| `application_windows` | When each group of applicants can apply | (`scheme_version_id`, `applies_to`) | `opens_on`, `closes_on`, `missing_values` |
| `amount_schedule` | One row per amount and period | `id` generated | `scheme_version_id` →, `component`, `amount`, `amount_type`, `currency`, `benefit_type`, `paid_to`, `frequency`, `calculation_note` *nullable*, `effective_from`, `effective_to` |
| `eligibility_rules` | One rule tree per claimant | (`scheme_version_id`, `claimant`) | `rule_schema_version`, `rule_definition` JSONB |
| `evidence` | One row per quoted fact | `id` generated; **unique** (scheme, version, `fact_key`, source, `locator`) | `scheme_id` →, `scheme_version_id` → *nullable for scheme-level facts*, `source_id` →, `basis`, `locator`, `quote` |
| `scheme_relationships` | "You can't have both", shown as a card note | (`scheme_id`, `related_scheme_id`, `relation_type`) | `note` |
| `sources` | Every official page or document | `id` text (`SRC-REV-RTC`) | `organisation_id` →, `title`, `url` unique, `tier`, `jurisdiction`, `source_type`, `publication_date`, `missing_values` |
| `source_checks` | Who read a source, when, and its hash | (`source_id`, `checked_on`, `checked_by`) | `via` *nullable*, `content_hash` *nullable*, `change` *nullable* |
| `institutions` | Colleges and universities | `id` text (`INST-ROI-UCD`) | `organisation_id` → unique, `jurisdiction`, `provider_type`, `publicly_funded`, `official_website`, `money_page` (from the checklist's `student_finance_page`), `missing_values` |
| `scheme_institutions` | Does this college take part in this scheme? | (`scheme_id`, `institution_id`) | `participates` (yes / no / unknown), `source_id` →, `locator`, `quote` |

## Fixed lists

One spelling each, used in both the YAML and the database.

- **jurisdiction:** `ROI`, `NI`. Organisations and sources may also be `UK`. A scheme's jurisdiction is that of **the organisation that runs it**. Who can use the scheme is decided only by its rules: the SFNI loan is `NI`, but it's for study in ROI.
- **category:** `government_grant`, `government_loan`, `tax_relief`, `hardship`, `bursary`, `scholarship`, `disability`, `accommodation`, `charitable`. Add `social_welfare`, `transport` or `private` (blueprint §6.4) when the first such scheme is recorded.
- **benefit_type:** `grant`, `loan`, `scholarship`, `tax_credit`, `tax_relief`, `fee_payment`, `service`.
- **paid_to:** `student`, `claimant` (a tax credit cuts that person's tax), `institution`.
- **amount_type:** `exact`, `up_to`. **frequency:** `per_tax_year`, `per_academic_year`, `one_off` (the whole award, even if it's paid in parts); add others when a record needs them.

## Decisions worth explaining

**Why rules are JSONB.** A rule is a tree of any depth. Storing it in tables needs a self-joining `rule_nodes` table and a recursive query just to read one rule, and we never query inside a rule. The engine always wants the whole tree. The cost is that PostgreSQL can't check what's inside, so Pydantic does that before loading, and `rule_schema_version` says which shape it is.

**Why `evidence` repeats what's in the rule tree.** The tree carries its own source and quote, so the engine can explain a result without a database. `evidence` holds the same facts as rows, which gives two things JSONB can't: a foreign key that rejects an unknown source, and an index that answers "this page changed, so which facts need re-checking?". Both copies come from the same YAML in the same load, so they can't drift apart.

**Why empty dates need a reason.** A date column can't hold `not_stated` (ADR 0004). The column is NULL and `missing_values` says why, for example `{"opens_on": "not_stated"}`. A CHECK makes each impossible without the other, so NULL never means "someone forgot".

**Why `application_windows` is its own table.** SFNI has four closing dates for one loan, depending on when the course starts. UCD's Think Again closes on different dates for full-time and part-time students. One `closes_on` column per version can't hold that.

**Why there's no stored "open" or "closed".** It's worked out from the dates when someone asks. A stored status is wrong the moment a deadline passes, unless a job updates it (R8).

`GET /api/v1/schemes/{id}` gives each window one of five statuses, for the date in Ireland. The last day to apply counts as open:

| Status | When |
| --- | --- |
| `closed` | The closing date has passed |
| `not_open_yet` | The opening date is still to come |
| `open` | It has started and hasn't ended. A date that's `not_applicable` counts as settled |
| `no_dates` | Neither date applies, for example because nobody has to apply |
| `check` | The official pages don't give enough to say. GrantEd never guesses "open" |

**Two tax years at once.** In January, a tax scheme has last year's record, to claim back now, and this year's. The questions ask about one year (`TAX_YEAR` in `app/profile/fields.py`), so the results use that year's rules only. The other year is on the scheme's page, below it.

**Why one `year` column.** `2026` or `2026-27`, with `schemes.year_basis` saying which kind. One plain unique constraint replaces two partial indexes on two nullable columns.

**Why text ids for some tables and generated ids for others.** Registers have a stable public id, so that's the key. A version's natural key is scheme plus year. It has a generated `id` only so that child tables need one column to point at it. The loader always matches on the natural key, and the generated id never leaves the database.

**`discretionary` isn't the same as a `Manual` rule node.** `discretionary` means that meeting every rule doesn't guarantee the money, because places or funds are limited. A `Manual` node is one requirement GrantEd can't check. The Rent Tax Credit has a `Manual` node (is the tenancy registered?) but isn't discretionary.

**`benefit_type` is on both schemes and amounts.** The amount's value is the truth. The scheme's is the headline used for filtering, needed because some schemes publish no amount. For those, the version's `amounts` is `not_stated` or `not_applicable` with an `amounts_note`: no `amount_schedule` rows, and the reason goes in `missing_values`.

**Participation has no year.** HEA and nidirect list colleges without saying which year the list is for. A year column would be a guess.

**Not in v1.0:** `courses` (rules use the student's answers, not a course catalogue) and a separate funder (no rule or screen needs it).

## Constraints the database enforces

| Rule | How |
| --- | --- |
| One version per scheme per year | `UNIQUE (scheme_id, year)` |
| No overlapping amounts for the same component | `EXCLUDE USING gist` on a date range (needs the `btree_gist` extension) |
| One rule tree per claimant | primary key (`scheme_version_id`, `claimant`) |
| No published version that isn't verified | `CHECK (publication_status = 'unpublished' OR verification_status = 'verified')` |
| Verified needs a date and a name; published needs a date | `CHECK` on each pair |
| An owner's decision written down by Claude keeps the owner's words | `CHECK` (ADR 0006) |
| A missing value always has a reason | `CHECK ((x IS NULL) = (missing_values ? 'x'))` for each such column. Two more refuse a misspelt column or an unknown reason |
| No fact or participation without a real source | foreign keys, plus a `CHECK` on `scheme_institutions` |
| Dates in order | `CHECK` on `valid_*`, `opens_on`/`closes_on` and `effective_*` |

Some rules span several rows, so the validator checks them, in CI and again before every load: published needs a tier-1 source and no open blocking question; `verified` allows no `not_researched` and no open blocking question; every rule field exists in `docs/fields.md`.

Four optional notes (`closes_rule`, `late_applications`, `apply_early_note`, `other_funding_note`) and `schemes.repayable` were added on Day 9. Records already used them, but the design had no column for them, so loading would have lost them. NULL means there's nothing to say, so they need no reason.

## Indexes beyond the keys

- `evidence (source_id)`: which facts depend on a changed source?
- `evidence (scheme_version_id)`: all the evidence for one result card.
- `scheme_versions (scheme_id) WHERE publication_status = 'published'`: the public catalogue.

With about 20 schemes, no index is needed for speed. These two evidence indexes support foreign keys PostgreSQL doesn't index by itself, and the partial index states the rule that public routes read published rows only.

## Loading

`load_research.py` runs in **one transaction**, so readers see the old data or the new data and never half of each.

1. Validate the YAML. Stop on any error.
2. Delete the rows nothing else points to: checks, evidence, windows, amounts, rules and links.
3. Upsert the rest by natural key, parents first: organisations → sources → schemes → versions → institutions.
4. Delete rows whose YAML entry has gone.
5. Insert the rows from step 2 again.

Running it twice changes nothing, because the YAML decides the final state. A version keeps its generated `id`, because it's updated and not replaced.

**What a reader sees.** Each query sees the old data or the new data, never half. An API request runs several queries, so it reads them all from one snapshot (`REPEATABLE READ`). Otherwise a load could land between two of them.

**Uniqueness checked at commit.** An organisation's name, a source's URL and a college's organisation are unique, but checked at the end of the transaction. Otherwise, an entry that changes its id and keeps its URL would clash with its own old row.

**Fact keys.** `evidence.fact_key` names what the quote supports: `description`, `valid`, `application.method`, `window.<applies to>`, `amount.<component>.<start date>`, `rule.<id>` or `relationship.<scheme>`. A quote for one part of a fact adds that part, such as `rule.<id>.increase`. A fact is `official` unless its record says `basis: interpretation`.

**Corrections.** A year can have more than one file (`research/README.md`, "Correcting a published record"), but only one row. The loader takes the published file, or the newest if none is published. The others stay in Git.

**Relationships.** A relationship may point to a scheme that has no record yet, so its foreign key would fail. The loader skips that link and says so, and does the same when a college takes part in a scheme with no record. The validator refuses to **publish** a version while a relationship points to an unrecorded scheme, so a student never sees one scheme without the warning about the other.

## The review queue and history, without extra tables

The original diagram had `change_events`, `review_tasks` and `audit_logs`. Nothing would have written to the last two, so ADR 0007 replaces all three:

| The admin page shows | Worked out from |
| --- | --- |
| Source changed | two checks in a row, made the same way, with different hashes in `source_checks` |
| Versions needing re-review | `evidence` rows that cite a source whose `change` is `under_review` |
| Verification queue | versions at `researching` or `awaiting_verification` |
| Who approved what, and when | `verified_on`, `verified_by` (`claude` or `owner`), `recorded_by` and `owner_confirmation`; the judgements stay in the YAML (ADR 0010), and Git history has everything else |

So "review required" is never stored on a version. That matters because a published version file is frozen (ADR 0004).

## Later (v1.1)

`users`, `assessments`, `assessment_answers`, `recommendations`, `saved_schemes` and `application_tracking` arrive with accounts (ADR 0001).
