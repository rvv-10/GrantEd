# Progress

Updated by `/handover` at the end of each session. Newest entries first.

## Schedule (re-baselined 22 Dec 2026)

Full scope is kept. Only the timeline moved. "Scope" means v1.0 as defined by the blueprint amended by ADRs 0001–0005 and the foundation plan; accounts, Redis/RQ and Terraform remain v1.1. Day numbers stay as in the plan.

| Week | Dates | Days | Focus |
| --- | --- | --- | --- |
| 1 | 16 Nov – Sun 3 Jan | 1–7 | Research, design, test setup. Days 2–7 run 22–30 Dec; 24–26 Dec and 31 Dec–3 Jan are buffer |
| 2 | Mon 4 – Sun 10 Jan | 8–14 | FastAPI, PostgreSQL, eligibility engine |
| 3 | 11 – 17 Jan | 15–21 | React, questionnaire, results |
| 4 | 18 – 24 Jan | 22–28 | Docker, AWS, deployment |
| 5 | 25 – 31 Jan | 29–35 | CI, source monitoring, review workflow, security |
| 6 | 1 – 7 Feb | 36–42 | Testing, documentation, release |
| Buffer | 8 – Sun 14 Feb | — | **End date: Sun 14 Feb 2027** |

## Current week: Week 1 (re-baselined: 16 Nov – 3 Jan), research, design and test setup

- [x] Decide R1–R3 (17 Nov): guest-only v1.0, YAML research by PR, defer Redis/RQ and Terraform
- [x] Create GitHub repo (17 Nov)
- [x] Commit scaffold: ADRs 0001–0003, PR template, folder structure (PR #1). README is still two lines (review A1)
- [x] Commit Claude Code setup: CLAUDE.md, .claude/settings.json, skills, this file (PR #1)
- [x] Protect `main` (confirmed via GitHub API, 21 Dec)
- [ ] Create a GitHub Project board with Week 1 issues
- [x] Foundation cross-review: spreadsheet + foundation PDF + repo (22 Dec). Owner answered Q1–Q4 → ADR 0004 (status model, missing-value markers), ADR 0005 (Claude checks, owner signs off, tracking moves into Git)
- [x] Migrate the frozen spreadsheet into `research/inventory.yaml`, `sources.yaml` and `questions.yaml`, all unchecked (22 Dec)
- [x] Day 2 (Claude, 22 Dec): 22 of 25 sources checked (date, check entry, hash), and 6 new official sources added. The 11 named schemes were confirmed and moved to `researching`. Q-006 answered; Q-002 and Q-003 answered early. **Waiting on the owner:** gov.ie and ico.org.uk block automated checks (see the owner review queue)
- [ ] Day 3: Rent Tax Credit record (tax year 2026, plus 2027 if published); answer Q-001
- [ ] Day 4: one ROI and one NI university checklist; SFNI Student Contribution Loan record; answer Q-003
- [ ] Day 5: check the ER diagram against both records; write `docs/database.md` and `docs/fields.md`; settle the Day 5 review findings below
- [ ] Day 6: write `docs/eligibility-engine.md`; set up `backend/pyproject.toml`, pytest, ruff; write `and3`/`or3`/`not3` with table-driven tests; hand-encode the Rent Tax Credit rule as a JSON fixture (restored from the foundation plan, review A3)
- [ ] Day 7: Claude's second check (≥ 24 h) of both records; owner's quick review of flagged items; handover; Week 2 issues

**Week 1 is done when:** ADRs are committed, both records are verified or have logged blockers, `database.md` and `eligibility-engine.md` exist, and `pytest` passes.

## Status by component

| Component | Status |
| --- | --- |
| Research database | Implemented as Git registers (22 Dec): 22/25 sources checked by Claude, 0 by the owner; no scheme record yet; spreadsheet frozen |
| Data model | Designed (ER diagram v0, in the foundation PDF only) |
| Eligibility engine | Designed |
| API | Designed |
| Frontend | Not started (Week 3) |
| Source checker | Designed (ADR 0003) |
| Deployment | Designed (Week 4) |

## Open research questions

The only copy is `research/questions.yaml` (ADR 0005). Open and blocking: Q-001 (Rent Tax Credit parent claim), Q-005 (income bands), Q-007 (private ROI colleges for the Student Contribution Loan). Open: Q-004 (conflicting disregard figures). Answered by Claude, waiting for owner review: Q-002, Q-003, Q-006.

## Owner review queue (ADR 0005: quick checks only Claude can't do)

1. **Two sources Claude couldn't open:** `SRC-DFHERIS` (gov.ie) and `SRC-ICO` (ico.org.uk) block automated requests. Open each link and confirm it loads the right site. Both are homepages, so no date is needed.
2. **Q-004:** Revenue's tuition-fee page gives the 2026 disregard as €2,350 / €1,175 in its Budget 2027 note, but €3,000 / €1,500 in the body. Nothing is needed yet; it's resolved on Day 3+ from the calculation subpage.
3. **Q-007:** two SFNI pages disagree on private ROI colleges. Nothing is needed yet; it may need an email to SFNI (Day 4).
4. **Primary-source change:** `SCH-ROI-SUSI-FEE` now cites SUSI's standing 2026/27 rates page instead of the Budget 2026 announcement (review D2). Agree?
5. **Answers to spot-check:** Q-002, Q-003 and Q-006. Search each linked page for the quoted sentence in `research/questions.yaml`.
6. **Interpretation:** `SRC-GOVUK-SF`'s date (2025-01-02) comes from page metadata, not visible text.

## Review findings still open (22 Dec cross-review)

Each is raised again on the day it's needed. A4, A7, B1, B2, B3, B6 and D3 were settled on 22 Dec (ADRs 0004/0005, new schedule). D4 was settled on Day 2: the "what is it" page was added, and DPC and ICO stay tier 1 as regulators for privacy facts.

| Id | When | Question |
| --- | --- | --- |
| A1 | Any time | README is two lines: was a fuller one written but never committed? |
| A2 | Day 6 | Repo is `GrantEd`, but foundation C5 says `granted` for code identifiers. Which applies? |
| A5 | Any time | Should the blueprint be marked where ADRs override it? |
| A6 | Day 5 | Are R4–R10 accepted decisions needing ADRs, and should the foundation PDF live in the repo? |
| B4, B5 | Day 5 | Where does post-publication "review required" live? Who writes `change_events`, `review_tasks`, `audit_logs` in v1.0? |
| C1 | Day 5 | Which field list is authoritative: blueprint §6.5, the spreadsheet or the ERD? (application URL, `change_summary`, `publication_date` and last verified are missing from the ERD) |
| C2 | Day 5 | Per-fact source links in the database, or version level only? |
| C3, C4 | Day 5/6 | `benefit_type` on scheme vs amount; `discretionary` column vs `Manual` nodes |
| C5 | Day 6 | What does a `Manual` node evaluate to? (affects the "UNKNOWN never TRUE" rule) |
| C6 | Day 6 | Scheme relationships as card notes only in v1.0, accepting that the SFNI Student Contribution Loan may show as likely for a SUSI-eligible student? |
| C7 | Day 3 | Rule tree grouping (AND/OR/NOT) is built only when writing YAML? |
| C8 | Day 5 | What a scheme's jurisdiction means; one value vocabulary |
| C9 | Day 3 | Which ids are stored in the database as stable keys; VER, COND and AMT formats (the SUSI URL host is settled: www.susi.ie) |
| C10–C14 | Day 5 | Year columns, `courses` dropped?, funder vs administrator, category list, ERD cardinality |
| D1, D2 | Day 3 | Should amounts cite announcements or rates pages? (AMT-0001's start date was a guess) |

## Known bugs

_None yet._

## Technical debt

- YAML shapes for `inventory.yaml`, `sources.yaml` and `questions.yaml` are interim until `docs/database.md` (Day 5), and nothing validates them until `validate_research.py` (Week 2).

## Decisions needing an ADR

- R4–R10 from the foundation plan (review A6), pending the owner's answer.

## Session log

### 2026-12-22
- **Built:** cross-review of the spreadsheet, foundation PDF and repo (30 findings); ADR 0004 and ADR 0005 (written); research registers migrated into Git (implemented, unchecked); schedule re-baselined to 14 Feb 2027; CLAUDE.md, architecture, PR template and research skill updated to match
- **Learned:** why status is three fields instead of one; why `not_researched` / `unknown` / `not_stated` / `not_applicable` beat a blank; why AI checking AI output still needs an independent human check
- **Open questions:** see "Review findings still open"
- **Also built:** official source hosts allowed in the cloud environment; Day 2 source checks (22/25 checked by Claude; gov.ie and ico.org.uk refuse automated requests); Q-002, Q-003 and Q-006 answered (waiting for owner review); Q-007 raised (conflict between SFNI pages)
- **Next task:** Day 3, the Rent Tax Credit record (tax year 2026, plus 2027 if published), starting from Revenue's "used by your child" conditions page for Q-001

### 2026-11-17
- **Built:** repo created; ADRs 0001–0003, folder scaffold and Claude Code setup prepared (designed, not yet committed)
- **Learned:** why a guest-only, stateless v1.0 shrinks scope and GDPR exposure; how PR review can act as a verification workflow
- **Open questions:** Q-001 to Q-006
- **Next task:** commit the scaffold and setup, protect `main`, then Day 2 source review
