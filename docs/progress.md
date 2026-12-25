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
- [x] Commit scaffold: ADRs 0001–0003, PR template, folder structure (PR #1). README written on Day 7
- [x] Commit Claude Code setup: CLAUDE.md, .claude/settings.json, skills, this file (PR #1)
- [x] Protect `main` (confirmed via GitHub API, 21 Dec)
- [x] GitHub task tracking: milestones and issues instead of a Project board (22 Dec). Week 2 is issues 6–13; the remaining research is issue 14
- [x] Daily Git workflow (22 Dec): owner set `main` to 0 approvals + auto-merge + delete merged branches; CI `validate-research` added; workflow written into CLAUDE.md; ADR 0006 (Claude records the owner's verification on explicit chat confirmation). The owner made `validate-research` a required check on `main` (22 Dec)
- [x] Foundation cross-review: spreadsheet + foundation PDF + repo (22 Dec). Owner answered Q1–Q4 → ADR 0004 (status model, missing-value markers), ADR 0005 (Claude checks, owner signs off, tracking moves into Git)
- [x] Migrate the frozen spreadsheet into `research/inventory.yaml`, `sources.yaml` and `questions.yaml`, all unchecked (22 Dec)
- [x] Day 2 (Claude, 22 Dec): 22 of 25 sources checked (date, check entry, hash), and 6 new official sources added. The 11 named schemes were confirmed and moved to `researching`. Q-006 answered; Q-002 and Q-003 answered early. gov.ie and ico.org.uk block automated checks, so the owner checked them in a browser (22 Dec)
- [x] Day 3 (Claude, 22 Dec): Rent Tax Credit researched (6 Revenue pages); Q-001 resolved; `research/schemes/sch-roi-rtc/` drafted with `scheme.yaml` + `2026.yaml` (status `researching`; 27 quotes machine-checked against the pages; student and parent rule trees). Q-008 resolved by the owner: Budget 2027 raises the credit to €1,150 / €2,300 from 1 Jan 2027, so `2027.yaml` is drafted too (same rules; amounts from the Budget announcement, to re-check against Revenue)
- [x] Day 4 (22 Dec): one ROI and one NI university checklist: owner chose UCD and QUB; `research/institutions.yaml` holds the 10-item checklist (blueprint §6.3) and per-scheme participation, validated in CI. www.ucd.ie and www.qub.ac.uk refuse automated requests (CloudFront 403), so items were filled from official national sources instead: HEA, SUSI, the 1916 Bursary site, nidirect and DfE NI (7 new sources, 13 quotes machine-checked). The owner then saved 12 UCD pages in a browser, and Claude read those copies (`via: owner_copy`). **UCD: all 10 items filled.** The owner saved 11 QUB pages plus Uversity's: **QUB: all 10 items filled** (disability support flagged as an interpretation). `research/award_screening.yaml` screens 40 awards for NI and ROI eligibility (29 include, 10 exclude, 1 needs evidence; all quotes machine-checked). Found `SCH-NI-SUPPORTFUNDS`, `SCH-ROI-SAA` and `SCH-ROI-UVERSITY` (all `discovered`). UCD awards chosen by the owner (22 Dec): `SCH-ROI-UCD-CNF` and `SCH-ROI-UCD-THINKAGAIN` (both `researching`; no version files yet). QUB awards chosen by the owner (22 Dec): `SCH-NI-QUB-BURSARY` and `SCH-NI-QUB-UFAF` (both `researching`; no version files yet). **Done 22 Dec:** SFNI Student Contribution Loan record drafted in `research/schemes/sch-ni-scl/` (`scheme.yaml` + `2026-27.yaml`, status `researching`, 17 quotes machine-checked, 10 rule nodes, SUSI exclusion kept as a card note per C6); Q-003 resolved. Q-007 resolved by owner decision (public ROI colleges only; flagged as interpretation)
- [x] Day 5 (22 Dec): ER diagram tested against all three version files in a throwaway PostgreSQL 16 (11 constraint breaks, all blocked); `docs/database.md` (12 tables), `docs/fields.md` (20 fields), ADR 0007 and `research/organisations.yaml` written; records updated; validator now enforces the design (13 broken copies, all caught). SFNI loan dates filled in from pages the owner found
- [x] Day 6 (22 Dec): `docs/eligibility-engine.md` and ADR 0008 written; `backend/pyproject.toml`, pytest and ruff set up, with a `backend` CI workflow; `and3`/`or3`/`not3` implemented and tested; Rent Tax Credit rule saved as a JSON fixture; the validator now has pytest tests
- [ ] Day 7, in three parts:
  - [x] Repository review, Q-004, README, Week 2 issues and handover (22 Dec)
  - [x] Claude's second check, at least 24 hours after the first, in three parts (23 and 25 Dec). A trial run on 22 Dec had already found three gaps in the Rent Tax Credit record
    - [x] Part 1 (23 Dec, 01:20 UTC): all 22 pages read again. 21 unchanged; the DfE NI homepage changed only in its news and publications lists. Every quote citing them is still there. The three gaps are fixed, and an unsupported "no documents are uploaded" was removed. `SCH-ROI-RTC` 2026 is `awaiting_verification`; 2027 stays `researching`
    - [x] Part 2 (23 Dec, 13:25 UTC): the other 18 pages first read by 13:19 UTC on 22 Dec, read again. All 18 unchanged, and every quote citing them is still there. The `SCH-NI-SCL` record now cites HEA for the €2,350 contribution (it was only in Q-009), quotes the exchange rate and the 30 June date, and words the 3-year residence rule as SFNI does
    - [x] Part 3 (25 Dec, planned for 23 Dec): the last 54 pages, four of them fresh copies saved by the owner. 40 unchanged; 14 SUSI pages gained only a Christmas opening-hours notice. Every quote citing them is still there. `SCH-NI-SCL` 2026-27 is now `awaiting_verification`
  - [ ] Owner reviews the flagged items and decides `verified` (ADR 0006)
- [x] The other 13 v1.0 schemes (issue 14), brought forward on 22 Dec at the owner's request, one PR each (PRs 17–29). Income limits were designed first (ADR 0009, PR 16). All 13 are drafted and `researching`; none is verified
- [x] Claude's second check of those 13 (25 Dec): 12 are `awaiting_verification`. `SCH-ROI-TFR` stays `researching` until 26 Dec, when its two new sources are due their second check
- [ ] Owner reviews the flagged items for those 13 and decides `verified`

**Week 1 is done when:** ADRs are committed, both records are verified or have logged blockers, `database.md` and `eligibility-engine.md` exist, and `pytest` passes.

## Status by component

| Component | Status |
| --- | --- |
| Research database | Implemented as Git registers and validated in CI: 120 sources, 16 version files (15 schemes), 20 schemes in the inventory. Nothing verified yet. 14 version files are awaiting the owner's verification; `SCH-ROI-TFR` 2026 is due its last second check on 26 Dec; `SCH-ROI-RTC` 2027 waits for Revenue's 2027 claim page |
| Data model | Designed (`docs/database.md`, ADR 0007); constraints tried in a throwaway PostgreSQL. No models or migrations yet (Week 2) |
| Eligibility engine | Designed (`docs/eligibility-engine.md`, ADR 0008); the three logic functions are implemented and tested. No rule models, operators or `evaluate` yet (Week 2) |
| API | Designed |
| Frontend | Not started (Week 3) |
| Source checker | Designed (ADR 0003) |
| Deployment | Designed (Week 4) |

## Open research questions

The only copy is `research/questions.yaml` (ADR 0005). Open: Q-010 (is a low income enough for the 1916 Bursary without a welfare payment?). Answered, not yet reviewed by the owner: Q-004, Q-005, Q-009. Resolved: Q-001, Q-002, Q-003, Q-006, Q-007, Q-008.

## Owner review queue (ADR 0005: quick checks only Claude can't do)

- **Q-004:** agree with the answer. The tuition fee disregard is €2,350 / €1,175 for 2026 and every later year. It's law: section 6 of the Finance (No. 2) Act 2026. Claude read the Bill as passed by both Houses, and the Irish Statute Book lists it as Act 46 of 2026.
- **`SCH-ROI-TFR` 2026** will be ready after the second check on 26 Dec. Flagged items:
  1. *Worked out by Claude:* the most you can get back (€930 full-time, €1,165 part-time, €1,400 for each further course). Revenue gives the rule, not these totals.
  2. *Interpretation:* the claimant must pay Income Tax. Revenue implies it for this relief.
  3. *Interpretation:* every course at a publicly funded college in Ireland or the UK counts as approved.
- **`SCH-ROI-RTC` 2026 is ready to verify.** Five flagged items:
  1. *Interpretation:* Revenue allows a second home for work or for an approved course. GrantEd models only the course.
  2. *Interpretation:* in the parent's claim, the "no HAP, Rent Supplement or RAS" rule is applied to the student's tenancy. Revenue only says "you".
  3. *From an example:* "in digs, only the room part counts" comes from Revenue's example of John in student digs, not from a stated rule.
  4. *Now confirmed:* 2026 keeps €1,000 / €2,000. The Finance (No. 2) Act 2026 applies the increase to 2027 and 2028 only (Q-008).
  5. *Old wording:* Revenue's conditions page still describes claiming for 2025, so the claim steps come from its "How to claim for 2026" section. It gives no opening or closing date (`not_stated`).
- **`SCH-NI-SCL` 2026-27 is ready to verify.** Four flagged items:
  1. *Interpretation, owner decision (Q-007):* public colleges only. SFNI's loan page says "private or public"; its 2026/27 guide says publicly funded.
  2. *Interpretation:* SFNI "usually" funds a first honours degree. Someone who already has one isn't ruled out, but sent to SFNI for a decision.
  3. *Worked out by Claude:* SFNI gives closing dates without a year. The years (31 May 2027 to 31 March 2028) come from its 9-month rule.
  4. *Two official figures (Q-009):* SFNI lends up to €2,500, but HEA gives the 2026/27 contribution as €2,350.

  It can't be published until `SCH-ROI-SUSI-FEE` is published too.
- **Ready to verify, with these flagged items** (all 2026-27):
  - Shared by several: SFNI's closing-date years are worked out from its 9-month rule (`SCH-NI-TFL`, `SCH-NI-MAINT`). SFNI says "EU National", but GrantEd's question groups EU, EEA and Swiss citizens (those two and `SCH-NI-DSA`). A previous degree means "SFNI decides", not a no (`SCH-NI-TFL`, `SCH-NI-MAINT`). SUSI's or SFNI's year dates are used where the provider gives none (`SCH-ROI-1916`, both UCD awards, both QUB awards). Income limits follow Q-005 / ADR 0009.
  - `SCH-ROI-SUSI-FEE`: second-chance students who already hold an award at the same level are an interpretation. €6,270 is the cap only when free fees cover the student but not the course.
  - `SCH-ROI-SUSI-MAINT`: the same second-chance interpretation. "At least 2 years" for a UK course is read from a rule about the college. One rate is €1,818.44 in one SUSI table and €1,819 in another; the exact figure is used.
  - `SCH-NI-TFL`: an Irish citizen from the Republic studying in NI may get a fee-only loan. The record says SFNI decides.
  - `SCH-NI-MAINT`: SFNI's web page says income "below £41,065", but its guides pay a grant at exactly £41,065, so that's included. One guide heading has £11,669 for London; three other places have £11,699.
  - `SCH-NI-DSA`: the postgraduate page gives £27,500 without naming the year.
  - `SCH-ROI-SAF`: a higher award is read as fine, because the guidelines only mention awards at the same level. No amount is published.
  - `SCH-ROI-1916`: Q-010. GrantEd doesn't ask about priority groups or international protection, because both are sensitive; it tells the student to check.
  - `SCH-ROI-FSD`: no amount, because the money goes to the college.
  - `SCH-ROI-UCD-CNF`: UCD lists the €58,470 income figure under how it assesses; the record treats it as a rule.
  - `SCH-ROI-UCD-THINKAGAIN`: UCD says "less than €50,840" once and "€50,840 or less" three times; the record uses the second.
  - `SCH-NI-QUB-BURSARY` and `SCH-NI-QUB-UFAF`: "NI/GB" and "ROI, EU and International" students are read as where the student normally lives.
- **Q-005, Q-009 and Q-010:** agree with the answers, or with following the stricter applicant guidelines for the 1916 Bursary (Q-010).
- **Scope:** do `SCH-NI-SUPPORTFUNDS`, `SCH-ROI-SAA`, `SCH-ROI-UVERSITY`, `SCH-ROI-SUSI-PG` and `SCH-ROI-SUSI-PT` join v1.0? They were found on the way and are only `discovered`.

## Review findings still open (22 Dec cross-review)

Each is raised again on the day it's needed. A1 was settled on Day 7: no fuller README was ever committed, so one was written. A2 (code uses `granted`), C5 and C6 were settled on Day 6 (ADR 0008). A6, B4, B5, C1, C2, C3, C8 and C10–C13 were settled on Day 5 (`docs/database.md`, ADR 0007). C4 was half settled: the `discretionary` column stays, because it means something different from a `Manual` node. A4, A7, B1, B2, B3, B6 and D3 were settled on 22 Dec (ADRs 0004/0005, new schedule). D4 was settled on Day 2: the "what is it" page was added, and DPC and ICO stay tier 1 as regulators for privacy facts. On Day 3 the owner approved: C7 (rule trees exist only in YAML), C9 (natural keys: scheme id; scheme + year; per-version condition ids; amount component + start date) and C14 (one rule tree per claimant per version). D2 was settled too: standing rates pages over announcements. D1 was settled with the SUSI maintenance record: SUSI publishes one total per rate for the year, so there's no mid-year row.

A5 was settled on 25 Dec: the blueprint now says that ADRs override it. Nothing is left open.

## Known bugs

_None yet._

## Technical debt

- `backend/scripts/validate_research.py` is hand-written, now with pytest tests. In Week 2, replace its checks with the Pydantic models, and `docs/fields.md` parsing with the `app/profile/` module.
- CI doesn't yet reject edits to a published version file, though ADR 0002 says it should. Needed before the first record is published (issue 13).
- Rent Tax Credit 2027 can't be verified yet: its application method is `not_researched`, because Revenue's claim page covers 2026 only. Re-check in January. The amounts are law, but Revenue's amount page hadn't been updated on 23 Dec.

- The fee-only Tuition Fee Loan for Irish citizens living in the Republic is a manual exception in `SCH-NI-TFL`, so those students see "SFNI decides". SFNI's fee-only pages give clear conditions, so it could be a rule of its own. That needs a new question field, and two checks of those pages.

## Decisions needing an ADR

_None right now. The owner's 25 Dec decision to hand verification to Claude is ADR 0010._

## Session log

### 2026-12-25 (verification handed to Claude)
- **Owner decided:** Claude verifies research, and works without stopping for routine steps. The owner is asked only about significant decisions, and still approves the launch
- **Built:** ADR 0010; validator rules for Claude's verification (implemented, tested); CLAUDE.md, README, PR template and skills updated
- **Learned:** why handing over a check should make the automatic checks stricter; why "verified by an AI" has to be said openly on the site
- **Next task:** verify the 14 waiting records, then Day 8 (issue 6)

### 2026-12-25 (second check, part 3)
- **Built:** second check of the last 54 pages; 13 records moved to `awaiting_verification`; gaps found by rereading each page against its record were fixed in `SCH-ROI-SUSI-FEE`, `SCH-ROI-SUSI-MAINT`, `SCH-NI-TFL`, `SCH-ROI-1916`, `SCH-ROI-SAF`, `SCH-ROI-FSD` and `SCH-ROI-UCD-THINKAGAIN`
- **Found on the way:** Irish citizens from the Republic who study in Northern Ireland may get a fee-only Tuition Fee Loan
- **Learned:** why a cap needs the case it applies to: €6,270 was recorded as SUSI's highest fee grant, but it's the cap for one case only
- **Also built:** the tuition fee relief and the 2027 Rent Tax Credit now cite the law instead of a Budget announcement. The Budget 2027 tax changes are in the Finance (No. 2) Act 2026, not the Finance Act 2026, which is an earlier Act
- **Next task:** the second check of the two new sources (26 Dec), then the owner's review, then Day 8 (issue 6)

### 2026-12-23 (second check, part 2)
- **Built:** second check of 18 pages; small corrections to `SCH-NI-SCL`, `SCH-NI-TFL`, `SCH-NI-MAINT` and `SCH-NI-DSA` (wording and quotes only; no amount, date or rule changed)
- **Learned:** why a figure in a note needs its own source: the loan record leaned on HEA's €2,350 without citing HEA, so its second check would have skipped that page
- **Next task:** part 3 at 17:10 UTC, then the owner's review

### 2026-12-23 (second check, part 1)
- **Built:** second check of the 22 pages first read by 01:12 UTC on 22 Dec; Rent Tax Credit record corrected (two new checks for the student or parent to confirm, a digs note, a stronger quote); status tests in `test_validate_research.py` no longer depend on where a real record has got to (tested)
- **Learned:** why a page with an unchanged hash can still hold a rule the record missed; why a test should set up its own state instead of borrowing it from live data
- **Next task:** the owner's review of `SCH-ROI-RTC` 2026; part 2 at 13:25 UTC and part 3 at 17:10 UTC

### 2026-12-22 (the 13 remaining schemes)
- **Owner decided:** GrantEd may ask both skippable yes-or-no questions, about disability (`SCH-ROI-FSD`, `SCH-NI-DSA`) and identifying as female (`SCH-ROI-UCD-THINKAGAIN`)
- **Built:** ADR 0009 and its validator checks (implemented, tested); 13 scheme records with every quote machine-checked against its page (drafted, not verified); 49 new official sources; new question fields in `docs/fields.md`
- **Learned:** why income is asked as a band; why "can't hold two awards" is a check for the college and not a rule about eligibility; why a page's own wording ("less than" or "or less") has to be recorded even when it contradicts itself
- **Found on the way:** the student contribution for 2026/27 is €2,350 (Q-009); HEA's two 1916 Bursary documents disagree on the welfare payment (Q-010); the Fund for Students with Disabilities also covers ROI students in Northern Ireland and Great Britain
- **Next task:** the three second checks on 23 Dec, then the owner's review. After that, Day 8 (issue 6)

### 2026-12-22 (Day 7, first part)
- **Built:** README; Week 2 issues and milestones; Q-004 answered; a trial run of the second source check. Claude now maintains this file without asking (CLAUDE.md, `/handover`)
- **Owner did:** made `backend` a required check on `main`, next to `validate-research` (confirmed through the GitHub API)
- **Found in the review:** CI doesn't protect published files yet; 13 of the planned 15 schemes have no slot in the schedule; `/research-record` pointed open questions at the wrong file (fixed)
- **Learned:** why unchanged hashes and matching quotes don't prove a rule is complete; why "directly" still means a PR when `main` is protected
- **Next task:** the two second checks on 23 Dec, then the owner's review. After that, Day 8 (issue 6)

### 2026-12-22 (Day 6)
- **Built:** three-valued logic (implemented, tested); engine spec and ADR 0008 (designed); test and lint setup with CI; tests for the research validator and for the engine's purity
- **Learned:** why one FALSE beats an UNKNOWN; why Python's own true/false has to be blocked for a three-valued type; why "unknown" needs a reason before it helps a student
- **Owner to-do:** mark `backend` as a required check on `main`, next to `validate-research`
- **Next task:** Day 7, the second source check (23 Dec, 13:50), then the owner's review of flagged items and the Week 2 issues

### 2026-12-22 (Day 5)
- **Built:** ADR 0007, `docs/database.md`, `docs/fields.md`, `research/organisations.yaml`; three records moved to the approved shape; validator checks for all of it (tested by hand)
- **Learned:** why empty log tables are worse than no log tables; why a missing date needs a reason next to it; why a rule tree is JSONB but its evidence is rows
- **Found on the way:** SFNI has four closing dates for one loan, so deadlines became their own table (12 tables, not the 11 first proposed)
- **Next task:** Day 6, `docs/eligibility-engine.md`, then `pyproject.toml`, pytest and ruff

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
