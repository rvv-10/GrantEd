---
name: research-record
description: Draft or update a GrantEd scheme research record as YAML in research/ from official sources, with every condition, amount and date traced to a source. Use when researching a scheme or a source change.
argument-hint: <scheme id, e.g. SCH-ROI-RTC> [year]
---

# /research-record — draft a scheme record from official sources

Scheme: $ARGUMENTS

Read `research/README.md`, `docs/database.md` (shapes and fixed lists) and `docs/fields.md` (fields a rule may use) first. Follow these rules without exception:

- **Only tier-1 sources verify.** These are government departments, SUSI, HEA, Revenue, Student Finance NI, official institution pages and official guidance documents. Tier-2 sources (Citizens Information, for example) can explain a rule. Tier-3 sources (news, blogs, forums) can only help you discover one.
- **Never invent or infer a rule.** If the source is vague, write `unknown`. Then add an open question to `research/questions.yaml` (the only copy) saying exactly what is unclear.
- **For every condition, amount and date,** record the source id, a locator (section heading or paragraph) and a short verbatim quote. Mark whether it's an `official` condition or an `interpretation` (your paraphrase).
- **Every source you read** gets a check entry in `research/sources.yaml` (`{date, by: claude, content_hash}`). No blanks: use the ADR 0004 markers.
- **Never edit a published version file.** If one exists for that year, follow "Correcting a published record" in `research/README.md`.
- **Amounts** always carry `currency`, `benefit_type`, `paid_to` and `effective_from`, `effective_to` and `amount_type` (`exact` or `up_to`). A rate that changes mid-year is two rows, not one.
- **Tax reliefs:** record who may claim (student, parent or other fee payer). Never present a parent's relief as money paid to the student.
- **Discretionary decisions** (committees, access offices) are `manual` conditions, never guessed. Give each a `kind`: `check`, or `exception` for another way in (ADR 0008).

Steps:

1. List the sources you'll use, with tier and URL. Add any missing ones to `research/sources.yaml`.
2. Read each source. If you can't fetch a page, look for another official source with the same fact. If there is none, record it as an open question and carry on. Don't fill the gap from memory.
3. Draft `research/schemes/<scheme-id-lowercase>/scheme.yaml` (if new) and the year file.
4. Set `verification_status: researching`. Re-fetch every source at least 24 hours later, confirm each quote still matches, add a second check entry (with `change` if the hash differs, ADR 0007), then set `awaiting_verification`. Then set `verified` with a `verification` block that explains every interpretation (ADR 0010). If two sources disagree, never give a firm yes or no on the disputed part: use a `manual` node. Never set `published` without my own chat message (ADR 0006). Run `python backend/scripts/validate_research.py` before committing.
5. Summarise the record in a table: condition → value → source → official/interpretation.
6. List the unknowns and open questions you found.
7. Suggest a branch name (`research/<scheme-id>`) and a PR description that fills in the research section of the PR template.
