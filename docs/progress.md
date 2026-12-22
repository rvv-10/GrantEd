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
- [x] Daily Git workflow (22 Dec): owner set `main` to 0 approvals + auto-merge + delete merged branches; CI `validate-research` added; workflow written into CLAUDE.md; ADR 0006 (Claude records the owner's verification on explicit chat confirmation). The owner made `validate-research` a required check on `main` (22 Dec)
- [x] Foundation cross-review: spreadsheet + foundation PDF + repo (22 Dec). Owner answered Q1–Q4 → ADR 0004 (status model, missing-value markers), ADR 0005 (Claude checks, owner signs off, tracking moves into Git)
- [x] Migrate the frozen spreadsheet into `research/inventory.yaml`, `sources.yaml` and `questions.yaml`, all unchecked (22 Dec)
- [x] Day 2 (Claude, 22 Dec): 22 of 25 sources checked (date, check entry, hash), and 6 new official sources added. The 11 named schemes were confirmed and moved to `researching`. Q-006 answered; Q-002 and Q-003 answered early. gov.ie and ico.org.uk block automated checks, so the owner checked them in a browser (22 Dec)
- [x] Day 3 (Claude, 22 Dec): Rent Tax Credit researched (6 Revenue pages); Q-001 resolved; `research/schemes/sch-roi-rtc/` drafted with `scheme.yaml` + `2026.yaml` (status `researching`; 27 quotes machine-checked against the pages; student and parent rule trees). Q-008 resolved by the owner: Budget 2027 raises the credit to €1,150 / €2,300 from 1 Jan 2027, so `2027.yaml` is drafted too (same rules; amounts from the Budget announcement, to re-check against Revenue)
- [x] Day 4 (22 Dec): one ROI and one NI university checklist: owner chose UCD and QUB; `research/institutions.yaml` holds the 10-item checklist (blueprint §6.3) and per-scheme participation, validated in CI. www.ucd.ie and www.qub.ac.uk refuse automated requests (CloudFront 403), so items were filled from official national sources instead: HEA, SUSI, the 1916 Bursary site, nidirect and DfE NI (7 new sources, 13 quotes machine-checked). The owner then saved 12 UCD pages in a browser, and Claude read those copies (`via: owner_copy`). **UCD: all 10 items filled.** The owner saved 11 QUB pages plus Uversity's: **QUB: all 10 items filled** (disability support flagged as an interpretation). `research/award_screening.yaml` screens 40 awards for NI and ROI eligibility (29 include, 10 exclude, 1 needs evidence; all quotes machine-checked). Found `SCH-NI-SUPPORTFUNDS`, `SCH-ROI-SAA` and `SCH-ROI-UVERSITY` (all `discovered`). UCD awards chosen by the owner (22 Dec): `SCH-ROI-UCD-CNF` and `SCH-ROI-UCD-THINKAGAIN` (both `researching`; no version files yet). QUB awards chosen by the owner (22 Dec): `SCH-NI-QUB-BURSARY` and `SCH-NI-QUB-UFAF` (both `researching`; no version files yet). **Done 22 Dec:** SFNI Student Contribution Loan record drafted in `research/schemes/sch-ni-scl/` (`scheme.yaml` + `2026-27.yaml`, status `researching`, 17 quotes machine-checked, 10 rule nodes, SUSI exclusion kept as a card note per C6); Q-003 resolved. Q-007 resolved by owner decision (public ROI colleges only; flagged as interpretation)
- [ ] Day 5: check the ER diagram against both records; write `docs/database.md` and `docs/fields.md`; settle the Day 5 review findings below
- [ ] Day 6: write `docs/eligibility-engine.md`; set up `backend/pyproject.toml`, pytest, ruff; write `and3`/`or3`/`not3` with table-driven tests; hand-encode the Rent Tax Credit rule as a JSON fixture (restored from the foundation plan, review A3)
- [ ] Day 7: Claude's second check (≥ 24 h) of both records; owner's quick review of flagged items; handover; Week 2 issues

**Week 1 is done when:** ADRs are committed, both records are verified or have logged blockers, `database.md` and `eligibility-engine.md` exist, and `pytest` passes.

## Status by component

| Component | Status |
| --- | --- |
| Research database | Implemented as Git registers (22 Dec): 22/25 sources checked by Claude, 2 more by the owner (the Irish Times is never checked: tier 3); no scheme record yet; spreadsheet frozen |
| Data model | Designed (ER diagram v0, in the foundation PDF only) |
| Eligibility engine | Designed |
| API | Designed |
| Frontend | Not started (Week 3) |
| Source checker | Designed (ADR 0003) |
| Deployment | Designed (Week 4) |

## Open research questions

The only copy is `research/questions.yaml` (ADR 0005). Open and blocking: Q-005 (income bands). Resolved: Q-001, Q-007 (owner decision: public ROI colleges only), Q-008. Open: Q-004 (conflicting disregard figures). Resolved (owner-reviewed 22 Dec): Q-001, Q-002, Q-003, Q-006, Q-007, Q-008.

## Owner review queue (ADR 0005: quick checks only Claude can't do)

Cleared on 22 Dec: the gov.ie and ico.org.uk pages were checked in a browser; the SUSI fee primary-source change was agreed; the quotes for Q-002, Q-003 and Q-006 were found, so those questions are resolved.

Waiting on the owner: nothing right now. Optional: the exact gov.ie sentence that gives the Rent Tax Credit start date (Q-008 currently relies on the owner's summary).

Coming up:
- **Q-004** (conflicting Revenue figures): Claude researches it in Week 1; it may come back as a short decision for the owner.
- **PR #2 sign-off:** after Claude's second check (23 Dec).

## Review findings still open (22 Dec cross-review)

Each is raised again on the day it's needed. A4, A7, B1, B2, B3, B6 and D3 were settled on 22 Dec (ADRs 0004/0005, new schedule). D4 was settled on Day 2: the "what is it" page was added, and DPC and ICO stay tier 1 as regulators for privacy facts. On Day 3 the owner approved: C7 (rule trees exist only in YAML), C9 (natural keys: scheme id; scheme + year; per-version condition ids; amount component + start date) and C14 (one rule tree per claimant per version). D2 was settled too: standing rates pages over announcements.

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
| C8 | Day 5 | What a scheme's jurisdiction means; one value vocabulary |
| C10–C13 | Day 5 | Year columns, `courses` dropped?, funder vs administrator, category list |
| D1 | SUSI record | AMT-0001's start date was a guess; re-derive it from the rates page (D2 rule) |

## Known bugs

_None yet._

## Technical debt

- YAML shapes for `inventory.yaml`, `sources.yaml` and `questions.yaml` are interim until `docs/database.md` (Day 5). An interim `backend/scripts/validate_research.py` (22 Dec) checks structure and status rules in CI, but it has no pytest tests yet (it was tested by hand against 13 broken copies). Add the tests on Day 6, and replace its hand-written checks with the Pydantic models in Week 2.

## Decisions needing an ADR

- R4–R10 from the foundation plan (review A6), pending the owner's answer.
- Approved 22 Dec, to record in an ADR or `docs/database.md` on Day 5: one rule tree per claimant in each version (`eligibility_rules` keyed by version + claimant); natural keys instead of VER/COND/AMT ids; new `paid_to: claimant` value for tax credits.

## Session log

### 2026-12-22 (Day 4)
- **Built:** `research/institutions.yaml` (UCD and QUB, all 10 checklist items each); `research/award_screening.yaml` (40 awards screened for NI and ROI students); 4 institution schemes chosen by the owner; 3 schemes discovered; validator checks for both new files (implemented, tested by hand; no pytest yet)
- **Learned:** why "no residence rule shown" isn't the same as "ROI students can apply"; why reading an owner's saved copy still counts as Claude's check, not the owner's
- **Limits:** QUB's Funding and Scholarships Finder wasn't read; nothing is verified. A second check of `via: owner_copy` sources needs fresh copies from the owner
- **Next task:** Day 5, `docs/database.md` and `docs/fields.md`

### 2026-12-22 (later)
- **Built:** Day 3 and the loan half of Day 4: Rent Tax Credit 2026 + 2027 and SFNI Student Contribution Loan 2026/27 records (researching, quotes machine-checked); Q-001, Q-007 and Q-008 resolved; ADR 0006; interim research validator + CI workflow (implemented, hand-tested; not yet a required check); daily Git workflow in CLAUDE.md
- **Learned:** why the owner's decision is recorded with their exact words; why GitHub can't let an author approve their own PR; what a required status check protects
- **Merged:** PR #2 (Days 2–4 so far) into `main` on 22 Dec at the owner's request, before the second source check. That's allowed because merging isn't verification (ADR 0004); the second check goes in its own PR
- **Next task:** Day 4's university checklists on `research/day-04-university-checklists`; the second source check (23 Dec) on `research/day-07-second-check`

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
