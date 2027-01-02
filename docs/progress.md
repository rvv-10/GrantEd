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
- [x] The owner made `frontend` and `e2e` required checks on `main`, next to `validate-research` and `backend` (29 Dec, confirmed through the GitHub API)
- [x] GitHub task tracking: milestones and issues instead of a Project board (22 Dec). Week 2 is issues 6–13; the remaining research is issue 14
- [x] Daily Git workflow (22 Dec): owner set `main` to 0 approvals + auto-merge + delete merged branches; CI `validate-research` added; workflow written into CLAUDE.md; ADR 0006 (Claude records the owner's verification on explicit chat confirmation). The owner made `validate-research` a required check on `main` (22 Dec)
- [x] Foundation cross-review: spreadsheet + foundation PDF + repo (22 Dec). Owner answered Q1–Q4 → ADR 0004 (status model, missing-value markers), ADR 0005 (Claude checks, owner signs off, tracking moves into Git)
- [x] Migrate the frozen spreadsheet into `research/inventory.yaml`, `sources.yaml` and `questions.yaml`, all unchecked (22 Dec)
- [x] Day 2 (Claude, 22 Dec): 22 of 25 sources checked (date, check entry, hash), and 6 new official sources added. The 11 named schemes were confirmed and moved to `researching`. Q-006 answered; Q-002 and Q-003 answered early. gov.ie and ico.org.uk block automated checks, so the owner checked them in a browser (22 Dec)
- [x] Day 3 (Claude, 22 Dec): Rent Tax Credit researched (6 Revenue pages); Q-001 resolved; `research/schemes/sch-roi-rtc/` drafted with `scheme.yaml` + `2026.yaml` (status `researching`; 27 quotes machine-checked against the pages; student and parent rule trees). Q-008 resolved by the owner: Budget 2027 raises the credit to €1,150 / €2,300 from 1 Jan 2027, so `2027.yaml` is drafted too (same rules; amounts from the Budget announcement, to re-check against Revenue)
- [x] Day 4 (22 Dec): one ROI and one NI university checklist: owner chose UCD and QUB; `research/institutions.yaml` holds the 10-item checklist (blueprint §6.3) and per-scheme participation, validated in CI. www.ucd.ie and www.qub.ac.uk refuse automated requests (CloudFront 403), so items were filled from official national sources instead: HEA, SUSI, the 1916 Bursary site, nidirect and DfE NI (7 new sources, 13 quotes machine-checked). The owner then saved 12 UCD pages in a browser, and Claude read those copies (`via: owner_copy`). **UCD: all 10 items filled.** The owner saved 11 QUB pages plus Uversity's: **QUB: all 10 items filled** (disability support flagged as an interpretation). `research/award_screening.yaml` screens 40 awards for NI and ROI eligibility (29 include, 10 exclude, 1 needs evidence; all quotes machine-checked). Found `SCH-NI-SUPPORTFUNDS`, `SCH-ROI-SAA` and `SCH-ROI-UVERSITY` (all `discovered`). UCD awards chosen by the owner (22 Dec): `SCH-ROI-UCD-CNF` and `SCH-ROI-UCD-THINKAGAIN` (both `researching`; no version files yet). QUB awards chosen by the owner (22 Dec): `SCH-NI-QUB-BURSARY` and `SCH-NI-QUB-UFAF` (both `researching`; no version files yet). **Done 22 Dec:** SFNI Student Contribution Loan record drafted in `research/schemes/sch-ni-scl/` (`scheme.yaml` + `2026-27.yaml`, status `researching`, 17 quotes machine-checked, 10 rule nodes, SUSI exclusion kept as a card note per C6); Q-003 resolved. Q-007 resolved by owner decision (public ROI colleges only; flagged as interpretation)
- [x] Day 5 (22 Dec): ER diagram tested against all three version files in a throwaway PostgreSQL 16 (11 constraint breaks, all blocked); `docs/database.md` (12 tables), `docs/fields.md` (20 fields), ADR 0007 and `research/organisations.yaml` written; records updated; validator now enforces the design (13 broken copies, all caught). SFNI loan dates filled in from pages the owner found
- [x] Day 6 (22 Dec): `docs/eligibility-engine.md` and ADR 0008 written; `backend/pyproject.toml`, pytest and ruff set up, with a `backend` CI workflow; `and3`/`or3`/`not3` implemented and tested; Rent Tax Credit rule saved as a JSON fixture; the validator now has pytest tests
- [x] Day 7, in three parts:
  - [x] Repository review, Q-004, README, Week 2 issues and handover (22 Dec)
  - [x] Claude's second check, at least 24 hours after the first, in three parts (23 and 25 Dec). A trial run on 22 Dec had already found three gaps in the Rent Tax Credit record
    - [x] Part 1 (23 Dec, 01:20 UTC): all 22 pages read again. 21 unchanged; the DfE NI homepage changed only in its news and publications lists. Every quote citing them is still there. The three gaps are fixed, and an unsupported "no documents are uploaded" was removed. `SCH-ROI-RTC` 2026 is `awaiting_verification`; 2027 stays `researching`
    - [x] Part 2 (23 Dec, 13:25 UTC): the other 18 pages first read by 13:19 UTC on 22 Dec, read again. All 18 unchanged, and every quote citing them is still there. The `SCH-NI-SCL` record now cites HEA for the €2,350 contribution (it was only in Q-009), quotes the exchange rate and the 30 June date, and words the 3-year residence rule as SFNI does
    - [x] Part 3 (25 Dec, planned for 23 Dec): the last 54 pages, four of them fresh copies saved by the owner. 40 unchanged; 14 SUSI pages gained only a Christmas opening-hours notice. Every quote citing them is still there. `SCH-NI-SCL` 2026-27 is now `awaiting_verification`
  - [x] `SCH-NI-SCL` 2026-27 (25 Dec) and `SCH-ROI-RTC` 2026 (26 Dec) verified by Claude (ADR 0010)
- [x] The other 13 v1.0 schemes (issue 14), brought forward on 22 Dec at the owner's request, one PR each (PRs 17–29). Income limits were designed first (ADR 0009, PR 16). All 13 are drafted and `researching`; none is verified
- [x] Claude's second check of those 13 (25 Dec): 12 are `awaiting_verification`. `SCH-ROI-TFR` waited for its new law sources, and was verified on 27 Dec
- [x] Those 13 verified by Claude (ADR 0010): 12 on 25 Dec, and `SCH-ROI-TFR` on 27 Dec

**Week 1 is done when:** ADRs are committed, both records are verified or have logged blockers, `database.md` and `eligibility-engine.md` exist, and `pytest` passes.

## Week 2 (4 – 10 Jan, started early on 25 Dec): FastAPI, PostgreSQL and the eligibility engine

- [x] Day 8 (25 Dec, issue 6): FastAPI foundation
- [x] Day 9 (25 Dec, issue 7): SQLAlchemy models and first migration
- [x] Day 10 (25 Dec, issue 8): load research into PostgreSQL
- [x] Day 11 (25 Dec, issue 9): rule models, operators and `evaluate`
- [x] Day 12 (25 Dec, issue 10): field registry and the evaluate endpoint
- [x] Day 13 (25 Dec, issue 11): read-only scheme catalogue API
- [x] Day 14 (25 Dec, issue 12): one set of validation models, and the Week 2 review
- [x] CI rejects edits to a published version file (25 Dec, issue 13)

## Week 3 (11 – 17 Jan, started early on 25 Dec): the website

- [x] Day 15 (25 Dec): React foundation: routing, layout, design tokens, and a page connected to the API
- [x] Day 16 (25 Dec): the questionnaire, one question at a time, chosen by the engine
- [x] Day 17 (25 Dec): the answers go to `/evaluate`, and results can be seen before the last question
- [x] Day 18 (25 Dec): the results in full: reasons, what's missing, next steps, deadlines, amounts, sources and check dates
- [x] Day 19 (25 Dec): browse, filter and search schemes, and a page for each
- [x] Day 20 (25 Dec): mobile, keyboard and screen-reader review, and clearer messages for mistakes (saved schemes need accounts, so they're v1.1)
- [x] Day 21 (25 Dec): the Week 3 review, and end-to-end tests (the plan's Redis day is v1.1, ADR 0003)

**Week 3 acceptance criteria (blueprint):** all met except background processing, which is v1.1. The assessment, results, scheme pages, search, filters, missing information and phone layout are each covered by an end-to-end test.

## Week 4 (18 – 24 Jan, started early on 25 Dec): Docker, AWS and deployment

- [x] Day 22 (25 Dec): the whole app in containers, started with one command
- [x] Day 23, in two parts:
  - [x] The plan, costs and permissions (25 Dec): `docs/deployment.md`
  - [x] The server's files (29 Dec): a locked preview, the tested images stored for the server, and updates that undo themselves
  - [x] The rest of the preparation (29 Dec): one script that creates everything on AWS, one that sets up the server, backup and restore, a request limit, and the owner's steps
  - [x] The AWS account, budget alerts, role, bucket and server (1 Jan), made by the owner with `create_aws.sh`
- [x] Day 24: the API online (1 Jan)
- [x] Day 25: the website online (1 Jan), with its own domain and HTTPS
- [x] Day 26 (2 Jan): backups, and a tested restore, on the real server
- [ ] Day 27: production settings, monitoring and HTTPS
- [ ] Day 28: end-to-end tests against the live site

The live site is the locked version (`staging`), and stays that way for v1.0 (ADR 0014).

## Week 5 (25 – 31 Jan, started early on 29 Dec): security and source monitoring

The deployment days wait for the owner, so these came forward.

- [x] Locked Python packages and a weekly check for known security holes (29 Dec)
- [x] Day 33 (29 Dec): the source checker
- [x] Days 31–32 (29 Dec): the read-only admin page: which records need attention, every record's status, and the official pages that changed
- [x] Day 34 (29 Dec): the security and privacy checklist (`docs/security-and-privacy.md`), and a draft privacy notice (`docs/privacy.md`). What waits for the hosting or the owner is listed in both
- [x] A legal and privacy assessment from official sources (31 Dec): `docs/compliance.md`. It replaces the brief for a lawyer, which the owner decided not to send
- [ ] The assessment's changes, for a launch in the Republic only (ADR 0011):
  - [x] Answers kept out of swap and crash dumps, "an AI wrote this" on the site, and the packages' licences (31 Dec)
  - [x] A privacy step, consent for the disability question, answers that survive a reload, and the privacy notice (31 Dec, ADRs 0012 and 0013)
  - [x] Drafts of the impact assessment, the procedures and the launch checklist (31 Dec). The owner hasn't accepted them yet
  - [x] A contact address in the notice, on every scheme's page and in How it works (31 Dec). The owner says the mailbox has two-step sign-in, and sends as "GrantEd Support"
  - [ ] The last gaps in the notice, and a check on the live server
- [x] Day 35 (31 Dec): the integration review: one record followed from a changed page to what a student sees, five made-up students, and every link. Two problems found and fixed
- [x] A second security review, with Cloudflare's security skill (31 Dec), and its five problems fixed
- [x] The API's own database user, which can only read (31 Dec)
- [x] Weekly security fixes for Python and Caddy as well as PostgreSQL (31 Dec)

## Week 6 (1 – 7 Feb, started early on 29 Dec): testing, documentation and release

- [x] Day 36 (29 Dec): made-up students for every rule, and a test that every requirement is covered
- [x] Day 39 (29 Dec): documentation: an architecture diagram, the API's addresses, and interview questions with short answers. Deployment steps are written as they're done
- [x] Day 37, in part (31 Dec): the end-to-end tests also run in Firefox and in the engine Safari uses. A real phone and more screen readers are still to do

- [x] Day 40, in part (31 Dec): the release check, on a fresh copy of the repository. Nothing broken was found. The live site's own logs, backup and settings wait for the hosting
- [x] Day 41, in part (31 Dec): screenshots in the README, a 5-minute demo and the sheet for testing with five students (`docs/student-test.md`). The demo on the live site waits for the hosting
- [x] Day 42, in part (1 Jan): weak spots, next steps and lessons (`docs/next-version.md`). The release waits for Days 26 to 28

## Before launch: more colleges and schemes (owner's plan, 29 Dec)

The owner asked for DCU, TU Dublin and Maynooth funding in v1.0, then approved a plan that starts with this research. Trinity joined it later the same day. Design and security come after it. Claude read the go-ahead as covering three more national schemes that the plan offered: SUSI's postgraduate grant, the accommodation fund for Traveller, Roma and care-experienced students, and Uversity.

- [x] DCU, Maynooth and TU Dublin added as colleges, with the national funds each takes part in (29 Dec)
- [x] The national schemes recorded, as four records: SUSI's fee and maintenance grants have different rules (29 Dec). All but the accommodation fund are verified (30 Dec)
- [x] The three universities' own awards: screened and drafted by three agents, then every record reviewed by Claude against its quotes
  - [x] DCU: 168 awards screened, 15 recorded (29 Dec). Most of the others are only a name on a list, so they're logged as needing evidence
  - [x] Maynooth: 114 awards screened, 27 recorded (29 Dec)
  - [x] TU Dublin: 56 awards screened, 24 recorded (29 Dec). One draft was dropped, because its last call was for 2025/26
- [x] Uversity verified (29 Dec): its page can now be read directly, a week after the first read
- [x] The DCU Educational Trust's and NUI's own sites read (29 Dec): 32 awards that were only a name are now explained, and 3 more schemes recorded. DCU's list is down from 103 awards needing evidence to 73
- [x] Trinity College Dublin, added by the owner on 29 Dec, with the same process as the other three:
  - [x] Added as a college, with the four national funds it takes part in (29 Dec)
  - [x] Its funding pages and its Calendar read, and 93 entries screened (29 Dec). Two of them group about 365 small prizes and postgraduate awards
  - [x] 42 awards recorded, and the 10-item checklist filled (29 Dec). A 43rd, the Irish School of Ecumenics Trust scholarships, was added on 30 Dec
- [x] Second read of every new page, at least 24 hours after the first, then verification
  - [x] The three pages on Student Finance NI's fees-only loan (30 Dec). `SCH-NI-TFL` 2026-27 is verified again, with the new rule
  - [x] DCU, Maynooth, TU Dublin, NUI and SUSI's postgraduate grants: 165 pages (30 Dec). 71 records verified: 16, 27, 24, 2 and 2
  - [x] Trinity: 66 pages (30 Dec). 42 of its 43 records verified. The Reid award waits for an answer to Q-011
- [x] Ask what a student studies (30 Dec), because most of the new awards are for one subject. A nursing student at TU Dublin now has 15 schemes that could fit, not 27

### Audit fixes (owner's go-ahead, 30 Dec)

A read-only audit looked at the site as a real student would. The owner answered its questions and asked for the fixes to start.

- [x] A loan with the wrong application route, and a wrong reason for families just over an income limit (30 Dec)
- [x] Notes for students that never reached the page (30 Dec)
- [x] Clearer income question, and help when someone is close to a limit (30 Dec)
- [x] "Fits you" kept apart from "you can apply now" (30 Dec)
- [x] A next step for a student who matches nothing, and other colleges' awards left out of the results (30 Dec)
- [x] What GrantEd covers, said on the site (30 Dec)
- [x] Plainer wording, in the English students here use (30 Dec)

### The new design

- [x] Approved by the owner on 30 Dec, as the baseline from now on: ["Panels in Ice, refined"](https://claude.ai/artifact/T7S22KTTKjAZoX2ufBiMKr) (a private prototype). A later change touches only what the owner names. Layout, colours, type, photos, panels, spacing, effects, components and phone layout stay as they are
- [x] Landing-page wording made more student-focused, in five short lines (30 Dec, prototype only)
- [x] A round of ten refinements from the owner: more space, a flat picture edge, a How it works page, a steady calendar and a Type filter (30 Dec, prototype only)
- [x] Built into the app, in four parts:
  - [x] The foundation (colours, type, panels, header and footer), the home page and How it works (30 Dec)
  - [x] The questions (30 Dec)
  - [x] The list of schemes, and a scheme's page (30 Dec)
  - [x] The results, and a scheme's page after the questions (30 Dec)
- [x] A new logo, "The fit", chosen by the owner from four concepts (31 Dec): in the header, the footer, the browser tab and a phone's home screen

## Status by component

| Component | Status |
| --- | --- |
| Research database | Implemented as Git registers and validated in CI: 356 sources, 134 version files (132 schemes), 134 schemes in the inventory. 132 version files are verified by Claude (ADR 0010). Of the other two, `SCH-ROI-TCD-REID` waits for an answer from Trinity (Q-011), and `SCH-ROI-SAA` for a page only the owner can save (not worth it: the fund closed on 16 October and is for this year only). Nothing is published |
| Data model | Implemented and tested (Days 9–10): 12 tables, two migrations that can be undone, and a loader that fills them from `research/` |
| Eligibility engine | Implemented and tested (Day 11): rule models, operators, money bands and `evaluate`, checked against all 138 recorded rule trees, each with its own example students (Day 36) |
| API | Implemented and tested: health check (Day 8), `POST /api/v1/eligibility/evaluate` (Day 12), `GET /api/v1/schemes` and `/schemes/{id}` (Day 13), `POST /api/v1/eligibility/questions` (Day 16), and `GET /api/v1/admin/review` (Days 31–32). Read-only, with no answer in any log or query |
| Frontend | Home page and error pages (Day 15), the questionnaire (Day 16), the results, with reasons, deadlines, amounts and sources (Days 17–18), and the schemes, with search, filters and a page each (Day 19). Reviewed for phones, keyboard and screen readers (Day 20). Implemented and tested, also end to end in a real browser (Day 21). The new design is on every page (30 Dec) |
| Source checker | Implemented and tested, and run once by hand against the 94 pages it can read (29 Dec). The first run on GitHub opened [issue 61](https://github.com/rvv-10/GrantEd/issues/61), with the same three pages |
| Deployment | Containers implemented and tested, and run by CI (Day 22). Deployed on a real AWS server, behind a password (1 Jan). Checked from outside (1 Jan) and from inside (2 Jan): backup, restore, updates, logs and HTTPS work. Memory kept off the disk didn't, and is fixed but not seen there yet |

## Open research questions

The only copy is `research/questions.yaml` (ADR 0005). One is open: Q-011, how much Trinity's Reid Entrance Exhibition is worth.

## Waiting for the owner

- **One line on the server (Day 27):** `check_server.sh` once more, to see that the fix of 2 January works there, because only the owner can sign in. It's in `docs/deployment.md`, under "Check the server".
- **One GitHub setting:** stop administrators skipping the checks (Settings, Branches, "Do not allow bypassing the above settings"). It was still off on 31 Dec. That day Claude merged PR 106 while it was behind `main`, because administrators may. The combination passed every check afterwards, and the merge script now refuses, but only the setting makes it impossible.
- **Only if GrantEd opens to students (ADR 0014):** the rest of `docs/launch-checklist.md`, such as who's responsible, the impact assessment, qualified advice, and the go-ahead to publish (ADR 0010). Nothing waits for these now
- **Scope:** `SCH-NI-SUPPORTFUNDS` and `SCH-ROI-SUSI-PT` stay `discovered` and wait for v1.1, unless the owner says otherwise.

The judgements behind each verified record are in its `verification` block.

## Review findings still open (22 Dec cross-review)

Each is raised again on the day it's needed. A1 was settled on Day 7: no fuller README was ever committed, so one was written. A2 (code uses `granted`), C5 and C6 were settled on Day 6 (ADR 0008). A6, B4, B5, C1, C2, C3, C8 and C10–C13 were settled on Day 5 (`docs/database.md`, ADR 0007). C4 was half settled: the `discretionary` column stays, because it means something different from a `Manual` node. A4, A7, B1, B2, B3, B6 and D3 were settled on 22 Dec (ADRs 0004/0005, new schedule). D4 was settled on Day 2: the "what is it" page was added, and DPC and ICO stay tier 1 as regulators for privacy facts. On Day 3 the owner approved: C7 (rule trees exist only in YAML), C9 (natural keys: scheme id; scheme + year; per-version condition ids; amount component + start date) and C14 (one rule tree per claimant per version). D2 was settled too: standing rates pages over announcements. D1 was settled with the SUSI maintenance record: SUSI publishes one total per rate for the year, so there's no mid-year row.

A5 was settled on 25 Dec: the blueprint now says that ADRs override it. Nothing is left open.

## Known bugs

_None yet._

## Technical debt

- With 130 records verified, the reply with the results is about 240 KB for a Trinity student, or 29 KB compressed (30 Dec). With no answers at all it's 486 KB, or 69 KB. Asking what a student studies barely changed it, because a scheme that doesn't match is sent too, with the reason.
- CI's end-to-end job takes about 7 minutes and stops at 15 (1 Jan). Much of that is opening every scheme's page, so it grows with each new record.
- GitHub starts timed jobs about 7 to 8 hours late, so the uptime check can't promise to notice an outage quickly (1 Jan). The weekly security build is asked for on Saturday morning because of that, and ran in time on 2 Jan (12:39 UTC).
- The website has been tested with one screen reader, Orca on Linux. NVDA, VoiceOver, TalkBack and a real phone are still to do before launch (Week 6).

- The results use tax year 2026. Moving them to 2027 is one line (`TAX_YEAR` in `backend/app/profile/fields.py`), planned for the autumn.
- One run in Safari's engine failed on 31 Dec, because ticking the consent box on the disability question didn't take. The next three runs passed. It wasn't reproduced: in Chromium on a slowed-down phone, 14 quick taps all worked. The likeliest cause is that the page was still sliding in. Worth trying on a real iPhone.

## Decisions needing an ADR

_None right now. The owner's 25 Dec decision to hand verification to Claude is ADR 0010._

## Session log

### 2027-01-02 (both tax years verified)
- **Checked:** the 17 pages and laws behind the two tax schemes, more than 24 hours after the first read. None had changed, and every quote we rely on is still there
- **Verified:** `SCH-ROI-RTC` 2026 and 2027, and `SCH-ROI-TFR` 2026 and 2027, after reading each record against its pages again. 132 of 134 are verified now. Nothing is published
- **For students:** a scheme's page shows 2026 first and 2027 below it, each with its own way to claim. The Rent Tax Credit is up to €1,150 or €2,300 for 2027, and up to €1,000 or €2,000 for 2026. The results still use 2026 only
- **Fixed:** a note on a parent's claim said "your Income Tax bill". It's the parent's
- **Found by the browser tests, and fixed:** with two years on one page, two parts had the same name, so a screen reader couldn't tell them apart. Each name now says its year. Nothing looks different
- **Seen working:** the weekly security build ran at 12:39 UTC today, before the server looks for it on Sunday
- **Learned:** why a new tax year is a new record, and not an edit to the old one: a student can still claim for 2026

### 2027-01-02 (Day 26, and memory that could reach the disk)
- **Owner did:** ran `check_server.sh` on the server. 20 of 22 checks passed: a backup copied to S3 and restored, no answer or visitor's address in any log, no answer in the database, HTTPS, the lock and the timers
- **Found by the other two:** the API's and Caddy's containers were allowed to have their memory moved to disk. An answer could have been in it. Only made-up ones have been sent so far, and the disk is encrypted
- **Why:** Docker sets that limit, but its `runc` part doesn't tell systemd when the limit is zero. So it's lost when Ubuntu reloads systemd, for example after a security update. The newest version of that code fixes it, and Ubuntu's doesn't have it. Read in the source, and seen on GitHub's machines
- **Fixed** (implemented, tested in CI, not yet seen on the real server): systemd itself now says that no container may use swap. CI reloads systemd before it looks. The test failed without the fix
- **Also fixed:** a change to our systemd files never reached a server that was already set up. Now the update script copies them
- **Learned:** why a setting needs checking later, and not only just after it's made

### 2027-01-01 (GitHub's late timetable, and the end-of-plan notes)
- **Found:** GitHub starts our timed jobs late. The daily page check is asked for at 04:41 UTC, and started between 12:16 and 13:12 on its first three days. The uptime check hadn't started by itself once in its first 90 minutes. It works when started by hand: a dead address opened [an issue](https://github.com/rvv-10/GrantEd/issues/121), and the real one closed it
- **Fixed before it mattered:** the weekly security build was asked for on Saturday evening, and the server collects it on Sunday at 03:40. Eight hours late, it would have missed by a week. It's now asked for on Saturday morning
- **Corrected:** the documents said that GitHub looks at the site every half hour. They now say what happens. A check on AWS would run on time, and is on the list for before opening. Behind a password, a late one is good enough
- **Faster tests:** the browser tests take 198 seconds on GitHub, down from 261, with four at a time (PR 120)
- **Written:** `docs/next-version.md` (Day 42): weak spots, what could come next, and lessons. The order is a suggestion. The release itself waits for Days 26 to 28
- **Learned:** why to look at when a job ran, and not at when it was asked to

### 2027-01-01 (Day 27, knowing when the site is down)
- **Built** (implemented, and tried on the live site, a dead address and an unlocked one): GitHub asks the site every half hour whether it's up, still locked, and has a certificate that isn't about to end. If not, it opens an issue
- **Decided:** it runs on GitHub and not on our server, because a server that's down can't say so. An uptime service would look more often, but needs another account
- **Learned:** why "still locked" belongs in an uptime check: a site that answers everybody looks healthy

### 2027-01-01 (a test that failed by chance)
- **Found:** the checks on `main` failed once after PR 117, so the server didn't get that version. The browser test looks for "ucd" in what the tab keeps, to prove that the answers are gone. React Router names each page visit with 8 random letters and digits, and one was `a03e1ucd`. The saved answers were empty, so nothing had leaked
- **Fixed:** the test now looks at the saved answers themselves, and checks that its pattern does find them before they're deleted. Whole tests get 60 seconds, because the longest took 27 of its 30
- **Seen working on the way:** the server only takes a version that passed every check
- **Learned:** why a red test needs a look at what it found, before running it again and hoping

### 2027-01-01 (GrantEd is online)
- **Owner did:** chose the free student domain, ran `create_aws.sh`, pointed the domain at the server and set the password. The script worked the first time it met the real AWS
- **Checked from outside, without the password:** 15 addresses, some written in odd ways, all refuse a stranger. Only the health check answers. The certificate is real and made by Let's Encrypt, and the security headers are there
- **Built** (implemented, tested on containers, not yet run on the real server): `check_server.sh`, one line that looks at the server from the inside. It covers memory kept off the disk, logs, backup, restore and updates. Four planted problems were each noticed
- **Bug found while writing it:** `grep --quiet` stops at the first match, which breaks the pipe. The script would have read "found" as "not found", and missed an answer in a log
- **Changed in the steps:** reaching the server through CloudShell, because the Connect button opens a new tab that the browser may block
- **Not done:** the checks inside the server, an uptime check, and the end-to-end tests against the live site
- **Learned:** why a check has to be seen failing before it can be trusted

### 2027-01-01 (two tax years at once)
- **Found:** Revenue put its 2027 rent and tuition pages up today, and the daily check caught it ([issue 61](https://github.com/rvv-10/GrantEd/issues/61)). Our Rent Tax Credit record for 2027 was waiting for them
- **Built** (implemented, tested): with two years' records, the results use only the year that the questions ask about, which is 2026. The other year is below it on the scheme's page, with its own way to claim
- **Decided:** the questions stay on 2026 for now. Students know what they paid last year, and that's what they can claim back in full. Almost nobody has paid 2027 fees yet. It moves on in the autumn, in one line of code
- **Without this:** once the 2027 records are verified, a student would have seen each tax scheme twice, with one year's answers judged against the other year's rules
- **Next:** correct the records from the new pages. They need a second read at least 24 hours after today's, so they can't be verified before 2 January
- **Learned:** why data with a year of its own needs the code to say which year it means

### 2027-01-01 (the AWS account)
- **Owner did:** created the AWS account, on the free plan
- **Found:** AWS's new sign-up has no root login and makes no separate users, so part 2 of the steps didn't fit. It's rewritten in `docs/deployment.md`
- **Checked,** in AWS's documentation, read as search results: EC2, S3, IAM, CloudShell, Session Manager, email alerts and budgets are in the free plan. The project is in Ireland
- **Not done:** the server isn't created. It waits for the domain name. `create_aws.sh` hasn't run on this kind of account yet
- **Learned:** why instructions for somebody else's website go out of date without anyone touching them

### 2027-01-01 (the AWS steps, checked again)
- **Owner asked for:** a guide through the AWS setup
- **Found and fixed in `docs/deployment.md`, before anyone followed it:**
  - It offered IAM Identity Center for the everyday user. That can create an AWS organization, and AWS says that moves a free account to the paid plan and ends its credits
  - The everyday user couldn't have made the spending alerts, because only the first login can allow that
  - It didn't say that the student pack and AWS's own checks can each take days
- **Checked:** the newest images can be downloaded without signing in, as the server will
- **Limit:** AWS's pages were read as search results only. Nothing has been created on AWS
- **Learned:** why steps that somebody else will follow need checking again just before they do

### 2026-12-31 (Day 40, the release check)
- **Checked,** on a fresh copy from GitHub, set up from the README:
  - It installs, and all 1,107 backend tests pass. The research is valid
  - All 132 addresses on the site, in a real browser: no errors, dead links inside the site, missing pictures or code names in the text. Every outside link uses `https`
  - A whole questionnaire on a phone size, with double taps, Back and Forward, and reloads. Nothing was lost or asked twice
  - The API down, a slow reply, wrong addresses, a search with no matches, and no JavaScript. Each says something useful
  - Every link between the documents
- **Already checked by GitHub on every pull request:** the containers from nothing, a backup and a restore, a bad update that's undone, the request limits, the locked site, and logs without personal data
- **Found and fixed:** the guide to the folders left out two of them
- **Found, and left alone:** with one scheme to act on, the top panel of the results is mostly empty on a phone. That's the approved design, so it's the owner's choice
- **Can't be checked yet:** anything on the real server, a real phone, and NVDA
- **For the owner:** GitHub's page still has an old description and no topics. Claude can't change repository settings from here
- **Learned:** why a release check starts from a fresh copy, and not from the folder that already works

### 2026-12-31 (a licence)
- **Owner asked for:** the right licence for GrantEd, chosen by Claude
- **Decided:** MIT. It's short, widely known, and lets anyone read, run and reuse the code. None of our packages' licences stands in the way
- **Not chosen:**
  - No licence: the code is public, but nobody would be allowed to reuse it
  - AGPL: anyone who ran a changed copy online would have to share their code. That's a good fit for protecting a service, but it puts people off a portfolio project
  - Apache 2.0: it adds terms on patents, which GrantEd doesn't need
- **Left out of it:** quotes from official pages, GrantEd's name and logo, and other people's photos, font and packages. The README says so
- **Decided:** the copyright line says "The GrantEd authors", because the owner doesn't want their name on the website. Claude kept it out of this file too
- **To know:** a later version can have another licence, but copies already made under MIT keep it
- **Learned:** why public code isn't the same as open source

### 2026-12-31 (a portfolio piece first)
- **Owner decided:** "keep it as a portfolio piece behind a password for now" (ADR 0014). Opening to students comes after v1.0, if they choose to
- **Changed:** documents only. The server's setup already locks the whole site and shows the verified schemes as a preview (tested on containers, not on AWS)
- **What it settles:** the owner's name isn't needed on the site. The impact assessment, the notice's gap and the go-ahead to publish wait too
- **What it doesn't:** the AWS account and the domain are still needed to put it online
- **Learned:** why duties come from whose data arrives, and not from how big a project is

### 2026-12-31 (a way to reach us)
- **Owner decided:** the address is contact.grantedsupport@gmail.com, and their own name shouldn't be on the site at all
- **Built** (implemented, tested): the address is in the privacy notice, on every scheme's page for reporting a mistake, and in How it works. The notice says that Gmail holds the messages
- **Still open:** the law asks for the controller's identity as well as an address. The notice says that the name was left out on purpose, and a marked gap still stops anything from being published
- **Found:** registering a business name would make the owner's home address open to anyone, so it's the wrong fix
- **Learned:** why "how to reach us" and "who we are" are two different duties

### 2026-12-31 (Day 41, showing the project)
- **Written:** `docs/student-test.md`, everything needed to test with five students: what to say, five made-up students, what each should find, and what to watch for. Nobody has been tested with yet
- **Checked:** each card was played in a real browser, using only what's on it. Every expected scheme was there
- **Added:** three pictures in the README, and a 5-minute demo in `docs/interview.md`
- **Learned:** why testers should play a made-up student: it protects them, and we know what they should have found

### 2026-12-31 (Day 35, the integration review)
- **Tested:** a made-up change to an official page, all the way through: the daily check, the admin page, a correction, publishing it, archiving the old file, and a new year. It's now a test that runs on every PR. Nothing real was published
- **Found and fixed, before it could matter:**
  - **A published record couldn't be corrected until the next year.** The rules say that a correction is a new file, but every file had to be named after its year, and there could be only one. Now `2026-27.2.yaml` corrects `2026-27.yaml`, and students see the old one until the new one is published. How to do it is in `research/README.md`
  - **A changed page behind a published record would have failed CI.** Marking it "under review" was refused, and a published file can't be edited to fix that. Now the admin page shows it instead
- **Also tested:** five made-up students, one at each college but Queen's, from the first question to the results. Nothing broke
- **Links:** every address a student can click is an official page. The daily check read most of them today, and none was gone. The sites that refuse automatic visits, mostly UCD's, can't be checked this way
- **Fixed in the daily check:** two Maynooth pages kept coming up because a menu changes its order. The rest of the page now decides ([PR 106](https://github.com/rvv-10/GrantEd/pull/106))
- **Decided:** the database didn't change. It still holds one record for each scheme and year, and Git keeps the others
- **Learned:** why a rule in a document needs a test that follows it from start to finish

### 2026-12-31 (the logo)
- **Owner decided:** "The fit", one of four concepts on [a private canvas](https://claude.ai/artifact/UbjeiQzadWXxvbFysRF3Fb). It's the cut-away corner of the site's panels, drawn as a G, with one lime piece that fits it
- **Built** (implemented, tested, and compared with the old site at seven widths): the logo in the header and footer, the tab icon, and an icon for a phone's home screen, which didn't exist before. Nothing else on the pages moved
- **Found on the way:** the new logo is wider, so on a small phone it pushed the menu onto a second line once "Results" was in it. There, the header now shows the symbol alone. A test measures it
- **Not done:** nobody has searched for a similar trademark. That's worth doing before launch
- **Learned:** why a logo needs a version without the name

### 2026-12-31 (two made-up students, start to finish)
- **Done:** two made-up students went through the whole site in a real browser: an engineering undergraduate at TU Dublin on a phone, and a part-time postgraduate at Maynooth on a laptop. No errors, and nothing broken on the pages
- **Found and fixed:** three questions said "this tax year". From 1 January that means 2027 to a student, but the tax records are for 2026, so an answer could be judged against the wrong year. They now say 2026, and so do two notes on tuition fee relief
- **Built** (tested): a test that fails if new tax records are verified and the questions still name the old year
- **Checked:** the list of schemes as it will look on four later dates. Closing dates pass as they should
- **To do before autumn 2027:** funds without a closing date, such as the Student Assistance Fund, still show after their year has ended. New records for 2027/28 replace them
- **Learned:** why words like "this year" age badly in a site whose data has a year of its own

### 2026-12-31 (answers last for the session only)
- **Owner decided:** answers are held only in the browser session, and cleared when it ends (ADR 0013)
- **Removed:** "Save for later" and its 30 days, built the same day. There was nothing to remove on the server: it never stored an answer
- **Checked** (tested in CI, and by hand on a local copy): the database is the same byte for byte before and after whole questionnaires. Marked answers weren't in the database's files, its log of every statement, or the API's log. During a questionnaire, the browser contacts only GrantEd
- **Not true, and said so:** "never sent to the server". The API still judges the rules, and that needs the answers for a moment
- **Owner decided, later the same day:** "Keep matching on server". That settles the question ADR 0013 left open, so ADR 0001's design stands
- **Learned:** why "not stored" and "not sent" are two different promises

### 2026-12-31 (the documents for a launch in the Republic)
- **Written, in draft:** the impact assessment, the privacy procedures, and a launch checklist with every gap found. The legal assessment now follows the Republic-only launch
- **Changed our mind:** an impact assessment looks required, not only wise. The DPC's rule of thumb is two risk factors, and GrantEd appears to meet three
- **Found:** Google says it offers no data processing agreement for free Gmail. That's in the checklist, for the owner to weigh
- **Not done:** nobody has accepted or reviewed these documents. The privacy notice still has gaps that only the owner or a real server can fill
- **Learned:** why a checklist should say who does each thing, and which ones really stop the launch
- **Next task:** what the owner answers first. Without that, a full run through the site as a new user

### 2026-12-31 (the privacy step, saved answers and the privacy notice)
- **Owner asked for:** a privacy step before the questions, a full privacy notice, and a fix for answers that are never stored
- **Found:** it wasn't a bug. ADR 0001 decided to store nothing. The real problem was that a reload lost everything
- **Decided (ADR 0012):** the server still keeps nothing. The student's own tab keeps a copy, and their device keeps one for 30 days only if they ask. No accounts
- **Built** (implemented, tested, and looked at in a real browser on two sizes):
  - "Before you start", which every student sees once. The button says they've read it, and nothing calls it consent
  - "Save for later", "Stop saving them" and "Delete my answers". A reload brings back the answers and works out the results again
  - The disability question asks for its own consent. The API refuses the answer without it, and the browser never saves it
  - The privacy notice at `/privacy`, linked from the footer and the privacy step
- **Can't launch yet:** the notice has marked gaps, such as who runs GrantEd. A test fails if anything is published while they're there
- **Learned:** why "store it on the server" is often the wrong fix for "it's gone when I reload"

### 2026-12-31 (the Republic of Ireland first)
- **Owner decided:** GrantEd opens only in the Republic at first. Northern Ireland comes later (ADR 0011)
- **Built** (implemented, tested): one file says where GrantEd is open. Seven Northern Irish schemes, two Trinity awards for students from the North, and Queen's are no longer shown anywhere but the admin page. 121 verified schemes are left. The questions about pounds and UK immigration status disappeared by themselves
- **On the site:** the words say "Republic of Ireland". The home page's "I'm from the North" is now "I'm starting college and money's tight", for the 1916 Bursary. Loans are gone from How it works, because every loan was Northern Irish
- **Learned:** why a switch needs a test that turns it back on, or nobody knows if it still works

### 2026-12-31 (three fixes from the assessment)
- **Built** (implemented, tested on containers in CI, not on AWS):
  - The two containers that see answers can't use swap, and the server saves no crash dumps. Each also has a memory limit, twice what it uses when busy
  - Every scheme's page and How it works say that an AI assistant wrote the page, as well as checked it
  - The site publishes its packages' licences at `/licences.md`, made by Vite on every build. No new package
- **Limit:** crash dumps are turned off by the setup script, which was tried in an Ubuntu container and not on a real server
- **Learned:** why "we don't write it to disk" has to include what the operating system does by itself
- **Next task:** the impact assessment and the other documents

### 2026-12-31 (legal and privacy assessment)
- **Owner decided:** no email to a lawyer or adviser. Instead, a full review from legislation and regulators' guidance, without contacting anyone
- **Written:** `docs/compliance.md`: 21 findings by risk, each with the exact article and what the code does today. It isn't legal advice, and it doesn't call GrantEd compliant
- **Found:** GrantEd shouldn't open yet. The disability question asks for health data with nothing that makes it lawful, there's no privacy notice, and Northern Ireland probably brings a UK representative, a fee and a complaints process
- **Found in our own code:** the planned server's swap file could put an answer on disk, so "never stored" isn't proven. Also, the built site leaves out its packages' licences
- **No action needed on:** cookies, automated decisions, a data protection officer, the Digital Services Act and the European Accessibility Act
- **Limits:** the ICO's site was read only as search results, and no live server exists to check. Five questions need someone qualified
- **Learned:** why "we don't keep it" doesn't mean "the law doesn't apply", and why the safest answer to a hard legal question can be to stop asking for the data
- **Next task:** keep answers out of swap, and test it

### 2026-12-31 (GitHub settings, and the privacy brief)
- **Owner did:** turned on secret scanning, push protection and private vulnerability reporting (confirmed through the GitHub API), and says Dependabot alerts are on too, which Claude can't see. Stopping administrators from skipping the checks was still off
- **Written:** `docs/privacy-brief.md`, two pages for someone qualified (replaced by `docs/compliance.md` later the same day). It has the official guidance on each of the five questions, our own view, and what to check. It isn't legal advice
- **Decided:** GrantEd will have a data protection impact assessment whether or not it must, because the regulator calls it good practice when it isn't clear
- **Found:** asking "Would you like to see funds for disabled students?" may avoid asking about anyone's health. It's in the brief, and nothing has changed on the site
- **Dropped:** the saved page for `SCH-ROI-SAA`. The fund closed in October and is for this year only
- **Learned:** why a lawyer can answer faster when each question already has a proposed answer to correct

### 2026-12-31 (Firefox and Safari)
- **Built** (implemented, tested): the end-to-end tests now also run in Firefox and in WebKit, the engine Safari uses. They run when the website changes, and every week. It isn't a required check
- **Found and fixed:** in Safari, a keyboard couldn't scroll the drawer that shows what's still possible. That matters on a short screen or with large text
- **Found:** nothing else that breaks in either. Five runs of a test ran out of time, because both are slower on GitHub's machines, so a whole test may take 90 seconds there. Each single check still gets 5
- **Looked at:** the main pages in WebKit, at a laptop and a phone size. They look as they should, except for a black square at the top left of some. A plain page with a blurred shadow further down gives the same square, so it's WebKit on Linux and not GrantEd
- **Limits:** WebKit on Linux is close to Safari, but it isn't an iPhone. A real one is still to do, and that corner is the first thing to look at. Firefox's pages were tested but not looked at
- **Learned:** why a test that's too slow and a page that's broken look the same until you read where it stopped

### 2026-12-31 (weekly security fixes)
- **Built** (implemented, and tested on real containers, not on AWS): GitHub builds and tests `main` again every Saturday evening, on the newest Python and Caddy. The server downloads the result on Sunday, with the newest PostgreSQL 16
- **Checked:** a test makes a good rebuild and a broken one. The good one replaces what's running, and the broken one is undone
- **Decided:** the rebuilt images keep the same commit name, because nothing in GrantEd changed. So the server compares the images themselves, not only their names
- **To know:** GitHub stops weekly and daily jobs in a public repository after 60 days without a change. That includes the daily check of the official pages
- **Learned:** why software that nobody touches still gets less safe with time

### 2026-12-31 (a database user that can only read)
- **Built** (implemented, and tested on real containers, not on AWS): the API now signs in to PostgreSQL as a user that can read the tables and nothing else. Only the step that loads the research has the owner's password
- **Why it matters:** the owner that the PostgreSQL image makes can do anything, even run programs. Read-only transactions stopped our own mistakes, but not someone who had broken into the API
- **Checked:** nine kinds of change are refused, every request still works, and a backup, a restore and an undone update all keep the new user working. CI tries a delete from inside the API's container
- **Decided:** no new service or package. The password is scrambled before it's sent, so PostgreSQL can't write it in a log
- **Learned:** why two locks that fail in different ways are better than one strong one

### 2026-12-31 (security review, and its five fixes)
- **Owner said:** use the security skill for a read-only review, then fix all five problems it found
- **Fixed** (implemented and tested on real containers, not on AWS):
  - **One visitor could stop the site for everyone.** With one address sending all it's allowed to, a second visitor now waits 0.5 seconds at worst. Before, they got no answer at all
  - **Downloads had no limit,** though AWS charges for what we send. Now everything has one, and the owner gets an email when far too much is sent
  - **Undoing a bad update failed if it had changed the database.** The older version now fills a new database. CI makes a bad update on purpose and checks
  - **PostgreSQL on the server never updated itself.** Now it does, every week
  - **One official site could stop the daily page check** by asking for a very long wait. It's now skipped, and listed in the issue
- **How the first was fixed:** the research stays in memory, and is read again only after a new load. A tighter limit covers questions and results, and the API uses both of the server's processors. Replies are identical to the old version's for 150 made-up students
- **Found by testing the fix:** it wasn't only slow. With enough requests at once, the API locked itself up: threads waited for database connections, and connections waited for threads. A test now sends 120 at a time
- **Decided:** no answer is ever kept. A test checks that what's in memory is the same whoever asked
- **Decided:** no limit by the hour, because a whole campus can share one address. So a determined visitor can still cost some money, and the email is what catches it
- **Still open:** Python and Caddy get security fixes only when something merges. A weekly build comes with the hosting
- **Learned:** why to test with a second visitor and not only measure the first; how two limited things that wait for each other can stop everything

### 2026-12-30 (what a student studies)
- **Built** (implemented, tested, and looked at in a real browser): one new question, "What do you study, or plan to study?", with 11 broad areas. 66 awards at DCU, Maynooth, TU Dublin and Trinity now use it
- **What changes for students:** at TU Dublin, an undergraduate in nursing has 15 schemes that could fit, not 27. At Trinity, an undergraduate in law has 26, not 34
- **Decided:** the areas are broad, and each award accepts every area its courses could sensibly come under. So a no is given only when the subject is clearly different, and the exact course is still something to check
- **Decided:** there's no "something else". A student whose course is a mix, or fits none, is told to choose "Not sure", so nothing is hidden from them
- **Checked:** the areas are our own, so each verified record has a written judgement for them. The quotes are on the pages read today, and 19 of them had to be a different one, because the obvious quote didn't name the subject
- **Learned:** why a wrong "no" is worse than one card too many, and how that decides how wide each area should be
- **Next task:** the security review, once the owner says the security skill can be used

### 2026-12-30 (Trinity verified)
- **Checked:** Trinity's 66 pages, more than 24 hours after the first read. None had changed, and every quote we rely on is still there
- **Verified:** 42 records, after reading each one against its pages again, with a written judgement for every interpretation. 130 of 133 are verified now. Nothing is published
- **Added:** the Irish School of Ecumenics Trust scholarships, €2,000 on each of four master's courses. They were logged as "named, with no rules", but the rules are on another Trinity page that we had already read
- **Fixed in the records:**
  - The Constantia Maxwell scholarship left out law's own conditions and religion's own closing date
  - The fund for Travellers didn't say that Trinity expects to hear from you in your first year
  - The sanctuary scholarship didn't say that it isn't open at the deportation stage
  - Five MBA awards didn't say that half is paid each year on a part-time MBA
- **Still open:** the Reid award (Q-011). Trinity's own pages give €9,000 and €6,000, so nothing can settle it but Trinity
- **Seen in the results:** a Trinity student gets 55 schemes, and the first few include awards for religion and law students, whatever they study
- **Learned:** why the second read is worth doing when no page has changed: every gap we found was in our own records
- **Next task:** ask what a student studies, so awards for other subjects are left out

### 2026-12-30 (71 records verified)
- **Checked:** the 165 pages of DCU, Maynooth, TU Dublin, NUI and SUSI's postgraduate grants, more than 24 hours after the first read. Every quote we rely on is still there. 34 pages had changed, and none in a fact: a "last updated" label, a menu, and a new list of questions about a PhD award
- **Verified:** 71 records, after reading each one against its pages again, with a written judgement for every interpretation. 88 of 132 are verified now. Nothing is published
- **Fixed in the records:**
  - Maynooth's 30% Club scholarship didn't say that the club's scholarships are for women. It's now something to ask about, because Maynooth's own page doesn't say so
  - One quote behind DCU's fee remission didn't show that it's about DCU
- **Found by looking at the results as a TU Dublin student, and fixed:** the first thing "to act on now" was a construction award that nobody applies for. Awards like that now say "No application needed" and aren't in that list, and the closest fit comes first when there's no date
- **Fixed:** DCU's pages say "Last updated: 2 weeks ago", which changes by itself. The daily check would have reported dozens of them for nothing
- **Not checked yet:** Trinity's 42 records, the accommodation fund and Rent Tax Credit 2027
- **Learned:** why correct records can still make a poor page: each award was right, and the order wasn't
- **Next task:** Trinity's second read (30 Dec, 22:30 UTC), then asking what a student studies

### 2026-12-30 (the new design, part 4: the results)
- **Built** (implemented, tested, and compared with the prototype side by side). The approved design is now on every page:
  - The results open with what to act on now, then the student's own year, then the schemes as cards, with the same groups and filters as in the list
  - Each card says "Looks like a fit" or "Could fit", and how much of the rule matched
  - After the questions, a scheme's page marks every requirement, and links to the questions that would settle it
- **Decided:** the prototype worked out those marks in the browser. In the app they come from the API, one for each line of the rule, because only the engine may judge
- **Decided:** a student who skipped questions reads "could fit so far", never "to act on now". The calendar shows eight schemes at most
- **Bug found in part 3, and fixed:** on a phone, "Opening soon" and "Closed this year" were squeezed side by side in the list of schemes. The phone rule was there, but a more specific one beat it. A test now measures it
- **Found by a wider test:** with text at 200%, the menu ran off the screen once "Results" was in it. Fixed
- **Not tested:** Safari, Firefox or a real phone
- **Learned:** why "nothing runs off the screen" isn't the same as "it can be read"

### 2026-12-30 (the new design, part 3: the schemes)
- **Built** (implemented, tested, and compared with the prototype side by side):
  - The list, as cards grouped by what a student can do: available now, opening soon, closed this year. With search, type, status, order, and schemes saved for later
  - A scheme's page: what it's worth and what to do next at the top, then one line for each requirement. Opening a line shows the official words behind it
- **Decided:** the prototype had no way to filter by college, level or place. The app already did, so those are behind "More filters"
- **Decided:** what the prototype shortened by hand stays as it's recorded, so some descriptions and requirements are longer than in the prototype
- **Decided:** saved schemes are only in the tab's memory, like the answers. Refreshing the page clears them
- **Fixed:** two notes on amounts showed students one of our own question numbers. The validator now refuses that
- **Tested:** every scheme's page with everything on it opened, by the automated accessibility check, on a laptop and a phone size
- **Learned:** why the page and the engine should read the same rule tree: a requirement can't be on one and not on the other

### 2026-12-30 (the new design, part 2: the questions)
- **Built** (implemented, tested, and looked at in a real browser at four widths):
  - One question fills the page, with a tile for each answer. Tapping one sends it, so there's no Continue except after typing a number
  - "Still possible" beside each question: how many schemes the answers haven't ruled out, by kind. On a phone it's a drawer at the bottom
  - The lines at the top are the parts, and a finished one takes you back to it
- **Decided:** the prototype worked out that count in the browser. In the app it comes from the API, because only the engine may judge a rule. It sends numbers and not names
- **Decided:** when a kind has more than 12 schemes, a bar replaces the dots. That will happen once every record is verified
- **Kept:** "Not sure" on every question, "Prefer not to say" on the private ones, the help with each question, and answers that survive a failed request
- **Found by a new test:** smooth scrolling can't keep up with quick tabbing, so the keyboard's place was off the screen for a moment, on every page. Scrolling is now instant while the keyboard is in use
- **Learned:** why a radio button is wrong for a choice that moves on by itself: the arrow keys choose too

### 2026-12-30 (the new design, part 1)
- **Owner said:** start building the approved design into the app
- **Built** (implemented, tested, and compared with the prototype side by side at laptop and phone sizes):
  - The colours, type, panels, photos, icons, header and footer. Every page has them. The questions, the schemes and the results keep their old layout until their own part
  - The home page, with the funding year calendar, and How it works
  - The API's list of schemes now says what each one is worth, because the home page shows it
- **Decided:** the prototype had its amounts and dates typed in. The app takes them from the API, so a few differ. The Rent Tax Credit says "Up to €1,000 or €2,000", because a couple can claim twice as much
- **Decided:** the calendar on the home page leaves out awards that only one college gives. Once every record is verified, there will be more than a hundred of those
- **Moved:** "What's in GrantEd so far" and the line on who checked the records are on How it works now. The first is still under the list of schemes, and the second is still on every scheme's page
- **Tested:** in a real browser at five widths and with text at 200%, and the automated accessibility check found nothing. The calendar is tested by keyboard and by tapping months
- **Found on the way:** with animations turned off, a panel sometimes measured its corner a moment too early. Fixed
- **Learned:** why a page built from real data shows gaps that a prototype hides

### 2026-12-30 (audit fixes: a home page for people who don't know what's out there)
- **Owner said:** students' real problem is not knowing what's available
- **Built** (implemented, tested, and looked at in a real browser):
  - The home page asks "Does any of this sound like you?" with six situations, such as "I missed the SUSI deadline", each leading to a scheme. One shows only if its scheme is visible, so nothing unpublished gets out
  - "What's in GrantEd so far", on the home page and under the list: the six colleges, and what isn't here yet
  - Search understands "tcd", "lone parent", "adhd", "digs", "skint" and a few more
  - "What fits you" is in the menu. "Start your assessment" is gone, because an assessment is something you're graded on
  - Seven descriptions now say "you" and not "the student"
- **Decided:** the home page asks for the list of schemes, but waits 3 seconds at most and works without it
- **Not done:** a way to check one scheme alone, without the other questions, and a description of each page for search engines
- **Learned:** why "no match" needs "and here's what we don't cover" beside it

### 2026-12-30 (audit fixes: what you can apply for now)
- **Built** (implemented, tested, and looked at in a real browser):
  - A scheme that fits but has closed is in its own section, "Fits you, but closed". A closed SUSI grant used to be under "Likely eligible"
  - Each card says what kind of help it is: a loan to pay back, money off an Income Tax bill, a payment to the college, or limited places
  - With several closing dates, it names the next one. A missing date now says whether nobody publishes it or we couldn't confirm it
  - "Only if an exception applies" is folded, with the names in view
  - Links to other sites open in a new tab. The results are only in the tab's memory, so following one used to lose them
  - The questions say "part 2 of 6" and not "with up to 44 more"
  - "Checked against the official pages" now says who checked: an AI assistant
- **Learned:** why the worst case is the wrong number to show, even when it's true

### 2026-12-30 (audit fixes: just over the limit, and who to ask)
- **Built** (implemented, tested, and looked at in a real browser):
  - A student whose income is the only thing in the way sees that scheme in full, under "Over the income limit", with what SUSI doesn't count and advice to ask first
  - Everyone's results end with "Stuck? Ask your college", with a link to their own college's page on money
  - Awards at other colleges are left out, and only counted
  - The income questions say which year, whose income to count, and to leave out Child Benefit
- **Decided:** "near the limit" isn't a figure somebody made up. It's true when a euro less of income would change the answer, so it follows from the bands (ADR 0009). With the €120,000 limit, that includes everyone above it, so the wording says "if you're only just over"
- **Decided:** the person to ask is the college's access office or student services. HEA's page names them for the Student Assistance Fund
- **Caught by a test:** leaving out other colleges' awards first made the database queries depend on the student's college, so a database log could have told students apart. Every student's queries are the same again
- **Added:** a test that fails if new records look at a later year than the income question names
- **Learned:** why a privacy test should compare whole queries and not look for one answer

### 2026-12-30 (audit fixes: notes that never reached the page)
- **Found:** the records held 157 notes on their rules, and the site showed none of them. Some are exactly what a student needs, such as "some private colleges aren't covered"
- **Decided:** a note is shown only if it has its own source and quote. The others are for whoever checks the record. So everything a student reads still comes from an official page
- **Built:** notes on the results and on each scheme's page (implemented, tested). Eight different ones, on ten records: private colleges SUSI doesn't cover, living outside the Republic, moving to Northern Ireland to study, free fees and the Student Assistance Fund, meeting the residence rule later, and what a tax credit can't do. Rent Tax Credit's were already sourced
- **Checked:** the eight pages these come from, read again today. The new quotes are all there
- **Learned:** why "we recorded it" isn't "we told them"

### 2026-12-30 (audit fixes: the wrong form and the wrong reason)
- **Owner decided:** when a result is close to a limit or nothing matches, point the student to someone who can help. The tone should be both a fellow student and a careful adviser, in Irish English. Part-time SUSI grants, Northern Ireland's support funds and more universities come in a later version
- **Fixed:** an Irish citizen from the Republic at a college in Northern Ireland was told to apply online for the fees-only loan. It has a paper form, EU26N, and no online application. Claude had read that and put it in a note that the site never shows. The loan now has its own record, `SCH-NI-TFL-FEES`, verified because all of its pages have been read twice
- **Fixed:** a family with one child, just over SUSI's income limit, was told "There are 8 or more dependent children" as a reason. It now names only the limit that's theirs
- **Checked:** the old and new engine gave the same results for 202,500 made-up students. The reasons changed for 253 of them, all in schemes with a higher income limit for larger families
- **Learned:** why the first version of that fix was too broad: it was right for SUSI, and made the reasons worse for two other schemes. Only the comparison showed it

### 2026-12-30 (ten refinements to the design)
- **Owner asked for:** a focused round of changes, with everything else left exactly as it was. All of it is in the prototype. The app hasn't changed
- **Landing page:** more space between and inside the panels, and slightly smaller headings. The picture now ends in a straight line, with three panels of the same size under it. The opening words are warmer, and "There's support out there. Let's find yours." is back from the project's history
- **New page, How it works:** the three steps, the six kinds of support and "Every reason has a source" moved here. New sections say what we ask, how matching works, what to do with the results, and answer five common questions
- **Calendar, two causes found and fixed:**
  - On the results page, the line of text beside the heading took one or two rows depending on the date, so the calendar jumped by 34 pixels. It now keeps its own row
  - The width of the names column was set on the chart and not on the slider under it. So the slider started 200 pixels too early, and the line jumped away from the pointer. Both now share one value
- **All schemes:** a shorter search box, and a Type menu that works with the search. A type is part of the address, so a filtered list can be shared, refreshed and reopened. Search words stay out of the address, as decided on Day 19
- **Small ones:** "Not only for high achievers" under Scholarships, and dates and links on one line in Next dates
- **Checked:**
  - Every day of the year on the calendar, at window widths from 700 to 2000, with a mouse and the keyboard: it never moves, and the line stays within a pixel of the pointer
  - Every type by link, direct address, refresh, back and forward, and together with the search, on a laptop and a phone size
  - All 26 links, with no console errors. The automated accessibility check found nothing, and text contrast passes
  - The questions, two scheme pages and the results outside the calendar are pixel for pixel the same as before, at six widths
- **Limits:** tested mostly in Chromium. Safari's engine was only looked at in two still pictures, and no real phone was used
- **Learned:** why "it doesn't move here" isn't enough: the jump appeared only at some window widths. Why a shared measurement should be set once, above everything that uses it

### 2026-12-30 (landing-page wording)
- **Owner decided:** the design is approved, and it's the baseline for GrantEd. They asked for one refinement: landing-page words that speak more to students, with nothing else touched
- **Changed, in the prototype only:**
  - "Student funding in the Republic and Northern Ireland. Free, no account." → "Rent and fees shouldn't run your life. Free, no account, North and South."
  - "Support students often miss" → "Does this sound like you?"
  - "Skip anything you like." → "No paperwork, no pressure." "Skip any question" is still further down the page
  - "Six kinds of support" → "More than just grants"
  - Under Scholarships, "You keep it" → "Not only for top marks". Some of the recorded awards go by need or income
- **Kept:** every other line, including the main heading, "Let's find yours" and the notes on what GrantEd can't decide
- **Checked:** the old and new pages were compared pixel by pixel at six widths, from 320 to 1920. Nothing moved, nothing outside those five lines changed, and five other pages were identical. The automated accessibility check found no problems, and text contrast still passes
- **Learned:** why to measure a new line in place before choosing it: several better-sounding ones pushed the page down on a phone

### 2026-12-30 (the fees-only loan, and the design)
- **Checked:** Student Finance NI's three pages on the fees-only loan, more than 24 hours after the first read. All unchanged, and every quote is still there
- **Changed for students:** an Irish citizen from the Republic who studies in Northern Ireland used to be told "SFNI decides". Now the Tuition Fee Loan has a clear rule for them, with one new question about where they lived. It's for fees only, and they apply on a paper form
- **Verified:** `SCH-NI-TFL` 2026-27 again. Its earlier verification was from before this rule
- **Owner decided, for the new design:** the "Current" direction, in the pale blue "Ice" colours, with the "Panels" layout, less text and a calendar that works on a phone. Prototypes come first, so nothing has changed in the app
- **Learned:** why changing a rule must undo its verification until every new page has been read twice
- **Next task:** 30 Dec, from 20:20 UTC: the second reads for DCU, Maynooth, TU Dublin and the national schemes, then Trinity

### 2026-12-29 (Trinity College Dublin)
- **Owner decided:** Trinity joins the college research, with the same process as the other three. They also made `frontend` and `e2e` required checks on `main`
- **Screened:** 93 entries: 67 are open to students from the Republic or Northern Ireland, 18 need evidence and 8 are only for others. **Recorded:** 42 awards, from hardship funds to MBA scholarships (drafted, not verified). 66 new official pages
- **For students from Northern Ireland:** the Titanic Belfast scholarship is only for them, and the Ekenhead scholarship is only for County Antrim
- **Decided:** hundreds of exam prizes share one entry, because nobody applies for them. PhD awards are screened and not recorded, as at the other colleges
- **Decided:** Trinity calls its income limits "guides, not hard barriers", so its bursaries never give a no because of income
- **Found:** Trinity's own pages disagree with each other. The Reid award is €9,000 on one page and €6,000 on another (Q-011, open). For the MBA scholarship with two closing dates, the record uses the earlier one
- **Learned:** why a rule book isn't always the newest source; why a limit that the college calls a guide can't be a firm no
- **Closing soon:** Trinity's undergraduate bursaries, 11 January 2027
- **Next task:** 30 Dec, from 15:45 UTC: the second reads, SFNI's fees-only pages first. Trinity's come last, late that evening

### 2026-12-29 (three universities and four national schemes)
- **Owner decided:** DCU, TU Dublin and Maynooth join v1.0, and research comes before design and security
- **Screened:** 338 awards at the three universities. **Recorded:** 73 new schemes in all, counting SUSI's postgraduate grants, the accommodation fund, Uversity and two NUI grants. All are drafted. Only Uversity is verified. The rest need a second read, at least 24 hours after the first
- **How:** one agent drafted each university. Claude then read every record against its quotes, and a script looked for every quote on the saved page
- **Decided:** an award gets a record only where the college publishes who can apply. A name on a list stays in `research/award_screening.yaml`, marked as needing evidence
- **Found:** many of DCU's named scholarships aren't separate awards. They're paid through its Access Programme, so a student doesn't have to look for them one by one
- **Fixed:** a prize paid once would have shown as money every year. Amounts can now say `one_off`
- **Fixed:** the `e2e` check failed at random. Some of GitHub's machines run a program of their own on port 443, which our test of the server also asked for. Found by opening the port 1,200 times on 20 machines and writing down what held it
- **Learned:** why "we couldn't find who can apply" has to be written down, and not left out; why a yearly amount and a one-time prize can't share one label
- **Next task:** 30 Dec, from 15:45 UTC: the second reads, SFNI's fees-only pages first

### 2026-12-29 (Day 23, everything ready for AWS)
- **Built:** a script that creates everything on AWS, one that turns a new Ubuntu server into the GrantEd server, a nightly backup, a restore, and a script to set the password. The owner's steps are in `docs/deployment.md`
- **Tested:** the AWS script against a pretend AWS (`moto`), running it twice too; the server's setup in an Ubuntu 24.04 container; and in CI, the server's own files over HTTPS, a backup, and a restore in place of the database. Nothing has run on the real AWS
- **Built:** a limit of 300 requests in 10 seconds from one address. It needs a Caddy add-on, pinned to an exact commit. The first try, 100, stopped our own end-to-end tests, and would have stopped a lecture hall that shares one address
- **Found:** that add-on writes the visitor's IP address to the log. It's now removed, and CI fails if one appears
- **Decided:** when the server is busy it gets slower and doesn't cost more. AWS's default is the other way round
- **Learned:** why a server should be allowed to add a backup but not delete one; why a backup nobody has restored isn't a backup yet
- **Next task:** 30 Dec, after 15:45 UTC: the second read of SFNI's fees-only pages. The rest of Week 4 waits for the owner's AWS account

### 2026-12-29 (Day 23, getting the server ready)
- **Owner decided:** one AWS server, as planned, paid for by a new account's credits for the first 6 months, with a free student domain. They've never had an AWS account
- **Found:** the plan said the server would show a locked preview before launch, but the app refused any preview on a public address. There's now a `staging` environment that may show one, where the whole site needs the password
- **Built:** the server's settings, storing the images that passed the tests, and an update script that goes back by itself if a new version doesn't start (implemented, tested on a development machine with real containers, a good version and a broken one)
- **Decided:** the server asks GitHub for new versions, instead of GitHub logging in to the server. So there's no key to steal and no port to open
- **Learned:** why the image that was tested should be the one that runs; why a missing setting should stop a server and not fall back to a default
- **Next task:** the backup, the restore and the AWS setup steps

### 2026-12-29 (Days 31–32, the admin page)
- **Built:** `/admin`, a read-only page with the records that need attention, every record's status, and the official pages that changed (implemented, tested, and opened in a real browser). Today it lists one record: Rent Tax Credit 2027
- **Decided:** the page is locked until a password is set, so forgetting to set one is safe. Without Caddy there's no lock, so another kind of hosting would need its own
- **Decided:** nothing can be approved on the page. That stays a pull request (ADR 0002)
- **Learned:** why a lock should start closed; why a strong password check can itself be used to overload a small server; why a password rule must match every way of writing an address
- **Next task:** 30 Dec, after 15:45 UTC: the second read of SFNI's fees-only pages (branch `research/fee-only-loan`)

### 2026-12-29 (Day 39, documentation)
- **Written:** an architecture diagram, a table of the API's addresses, and `docs/interview.md`: the blueprint's interview questions with short answers, what each choice cost, and where to look in the code
- **Corrected:** lines that described the admin view as if it existed, and install steps that only worked on Mac and Linux
- **Left:** deployment steps, which are written as each one is done
- **Next task:** 30 Dec, after 15:45 UTC: the second read of SFNI's fees-only pages (branch `research/fee-only-loan`). After that, the read-only admin view

### 2026-12-29 (Day 36, example students for every rule)
- **Built:** made-up students for all 19 rules, with the result each should get worked out from the official quotes. They include every income limit, one euro either side, for the smallest and largest families
- **Built:** a test that gets each requirement slightly wrong, one at a time (more than 500 ways), and expects a student's result to change. The first try missed 86, so the examples were filled in. One is left, and it's harmless
- **Found by writing the results by hand, and fixed in three records:**
  - `SCH-NI-MAINT` and `SCH-NI-DSA`: a student at a private college in the Republic was told an exception might help. SFNI's exception is only for private colleges in the UK
  - `SCH-ROI-FSD`: a student whose course was too short or part-time was told about an exception that's only for colleges elsewhere in Europe
- Nobody was told no by mistake. The pages are the same ones, already read twice, and each change has a written judgement
- **Learned:** why the expected answer must come from the source and not from the program; why breaking the code on purpose shows more than counting covered lines

### 2026-12-29 (Day 34, security and privacy)
- **Reviewed:** every privacy and security claim, each with the test or check behind it, in `docs/security-and-privacy.md`. Marked fake answers were sent while PostgreSQL logged every statement, then searched for in both logs and the database's files. None was there
- **Found and fixed:** nothing checked that the research's links start with `https://`, so one that runs code could have reached the website. They were all fine, and CI now refuses any other kind
- **Found and fixed:** "no IP address in a log" had only been checked by hand. CI now checks it on the running containers, with a marked answer too
- **Written:** a draft privacy notice, a short list of risks to students, and five questions for someone qualified. Not published
- **Still open:** a request limit, HSTS, a read-only database user and the host's own logs all wait for the hosting decision
- **Learned:** why "we checked it once" and "a test would fail" are different claims; why not storing answers still counts as using them

### 2026-12-29 (Queen's and two funds)
- **Recorded:** Queen's isn't in the Student Assistance Fund or the 1916 Bursary. The official list of colleges for each leaves it out, and both pages were read again today, unchanged. A Queen's student was told to ask about both, and now isn't
- **Kept:** the Fund for Students with Disabilities still shows for Queen's, because it covers students from the Republic who study in Northern Ireland
- **Learned:** why a "no" can come from a page that lists everyone who's in, but only if the page is meant to be the whole list

### 2026-12-29 (Day 33, the source checker)
- **Built:** a script that reads the official pages again every day, checks that every quote we rely on is still there, and keeps one GitHub issue with the pages that need a look (implemented, tested). It asks each site's `robots.txt` first, waits between pages, and never changes the research
- **Tried on the real pages:** 87 unchanged, 3 to look at, and 4 with news on pages we quote nothing from. All of SUSI's are its Christmas closing dates. No fact changed
- **Decided:** it checks quotes and not only the page as a whole, so it can say which rule or amount is at risk. A page that doesn't answer today is only logged, and one that refuses us is reported
- **Decided:** the issue never repeats a page's own words, because anyone could have written them
- **Limits:** 28 of the 122 pages can't be checked this way, mostly UCD's and Queen's, which refuse automatic visits. A site that puts a notice on every page makes all its pages show up at once
- **Learned:** why an alarm that goes off for everything soon gets ignored; why a check should fail loudly when nothing at all looks right

### 2026-12-29 (locked packages)
- **Built:** lock files that name every Python package, direct or not, with its fingerprint. CI and the containers install only those, so two builds are the same (implemented, tested)
- **Built:** a weekly check of Python and npm packages for known security holes. None today. It isn't a required check, so a hole announced overnight can't block an unrelated change
- **Hardened:** the GitHub Actions we use are pinned to exact commits, and no longer leave the repository's token on disk
- **Tool:** uv makes the lock files. It isn't needed to install or run GrantEd. The alternative, pip-tools, makes a file for one operating system only, and the owner is on Windows
- **Learned:** why fixing your own versions isn't enough when packages bring in others; why a tag like `v4` can change under you and a commit can't

### 2026-12-29 (a faster "next question")
- **Fixed:** asking for the next question took about 130 ms with every answer given, because each earlier answer meant judging every rule again. It now judges only the rules that read that answer, and takes about 40 ms, no slower than the results. A few people can no longer stall the site as easily
- **Checked:** the new way and the obvious one give the same list for 660 made-up students, 60 of them in a test. Another test counts the work instead of timing it, so a slow computer can't make it fail
- **Still to do:** a limit on how many requests one visitor can send. It belongs in the hosting, so it waits for that decision
- **Learned:** why remembering what an answer can affect beats making the whole check faster; why a test should count work, not seconds

### 2026-12-29 (landlord question and safety fixes)
- **Owner decided:** the design is on hold, and all other work goes on. PR 55 merged
- **Fixed:** the landlord question now names the four kinds of landlord in the law, so a student in university-owned rooms isn't wrongly told no
- **Safety, each with a test:**
  - The check that protects published records now reads the status as YAML. Writing `"published"` in quotes used to get past it
  - With a public address, the API refuses to start unless it's in production. Before, a forgotten setting on a server meant a preview of unapproved schemes
  - Production refuses the database password that's written in `docker-compose.yml`
  - A bad request gets at most 20 errors back. A 61 KB one used to get 508 KB
- **Learned:** why a check that searches text can be fooled where one that reads the format can't; why a safe default matters more than a reminder in a document

### 2026-12-27 (tuition fee relief verified)
- **Checked:** the law behind the tuition fee relief (`SRC-ISB-TFR-2001`), more than 24 hours after the first read. Unchanged, and its quote is still there
- **Verified:** `SCH-ROI-TFR` 2026. All 15 schemes now have a verified record, and 15 of 16 version files are verified. Only Rent Tax Credit 2027 is left. Nothing is published
- **Judgements written:** publicly funded colleges, fees at or below the disregard, paying Income Tax, and the amounts Claude worked out
- **Tests:** verifying the record brings its tax and fee questions into the questionnaire, so the end-to-end student now answers them. The database and end-to-end tests were run locally before pushing
- **Learned:** why verifying a record is a change students can see, and not only a label
- **Next task:** waiting for the owner: merging PR 55, the landlord question's wording, and the design direction

### 2026-12-26 (last second checks)
- **Checked:** the three law pages first read on 25 Dec, more than 24 hours later. All three are unchanged, and every quote citing them is still there. Q-004 is resolved
- **Verified:** `SCH-ROI-RTC` 2026 (14 of 16 version files are now verified)
- **Found by reading the records as the verifier, and fixed in the Rent Tax Credit (2026 and 2027):**
  - A student renting a second home for work was told no. Revenue allows it, so it's now something to ask about
  - "Another State body" as landlord was too wide. The law names four kinds, and a university isn't one
  - A parent was told no if the landlord was any relative. The law's list has no cousins, so a distant relative is now something to ask about
- **Fixed in the tuition fee relief:** part-time and postgraduate courses at public colleges have their own Revenue lists, so they're now a check and not a firm yes; a qualification equivalent to a degree is no longer a no; the €930 and €1,165 limits are for one academic year of a course
- **Not verified:** `SCH-ROI-TFR` 2026. It now cites the law for how the relief works, and a new source needs a second read at least 24 hours later
- **Learned:** why a page that hasn't changed can still show that a rule was wrong; why a firm "no" needs the full legal definition and not a summary of it
- **Next task:** the second check of `SRC-ISB-TFR-2001` (27 Dec, after 15:15 UTC), then verify `SCH-ROI-TFR`

### 2026-12-25 (Day 22)
- **Owner did:** tried the assessment, results and schemes on their own machine. All looked good
- **Built:** Dockerfiles for the API and the website, a Caddy front door and `docker-compose.yml` (implemented, tested from an empty database). `docker compose up --build` starts everything
- **Changed:** CI's end-to-end tests now run against the containers, so they test what will be deployed. Three new tests cover what only Caddy does
- **Fixed on the way:** a 60 MB request is now refused at the door. It used to be read into memory first
- **Decided:** no Redis container (ADR 0003). Images are built from a list of allowed files, not a list of forbidden ones. Database changes and the research load run as a separate step before the API starts, so a failed load stops a release
- **Checked:** stopping the API or the database gives a clear error and recovers; no IP address or web address reaches a log; production refuses to start with the preview on
- **Learned:** why packages are copied before code; why "started" isn't "ready"; why a build image and a running image are different things
- **Also done:** the plan half of Day 23, with prices from AWS's own price list. Nothing is created on AWS
- **Next task:** the last second checks (26 Dec), then the rest of Day 23 once the owner decides

### 2026-12-25 (Day 21)
- **Reviewed:** all of Week 3's code, and the results of nine made-up students sent through the real questionnaire, read one by one
- **Found and fixed:**
  - A student with one child and a high income was told the SUSI grant needs "4 or more dependent children". Day 18 had fixed this only for exact incomes, and the real form uses bands. The engine now prefers the way in with the fewest open questions
  - The same reason could appear twice when two routes ask for the same thing
  - Nobody could be "likely eligible" for a SUSI grant, because everyone got a check about earlier study. The rules for SUSI, the Student Assistance Fund and UCD Think Again now show such a check only to students it can affect. The sources are the same, and each change has a written judgement
- **Built:** 7 end-to-end tests at two screen sizes, run by CI on every PR (implemented, tested). They replace the scripts Claude had been running by hand
- **New development dependencies:** Playwright and its axe add-on. Nothing is added to the site itself
- **Learned:** why tests built on tidy inputs miss what real ones do; why "closest" needs a tie-break; what an end-to-end test proves that a test with a made-up API can't
- **Next task:** the last second checks (26 Dec), then Week 4: Docker, AWS and deployment

### 2026-12-25 (Day 20)
- **Built:** an accessibility review and its fixes: scheme filters that fold away on a phone, mistakes that are read out, clearer messages for mistakes, bigger tap targets, and very large text that no longer runs off the screen (implemented, tested)
- **Found by using it, not by the automated check:** a screen reader never read out a mistake on a multiple-choice question; "Skip to main content" on an earlier question jumped to the newest one; going back to question 1 lost the keyboard's place; high-contrast mode marked "Schemes" as the current page everywhere. All fixed. The first three now have a test
- **How:** the real Orca screen reader drove a real Chromium, before and after the fixes, and its speech was compared. The whole assessment was also done with only the keyboard
- **Limits:** not tested with NVDA, VoiceOver, TalkBack or a real phone
- **Learned:** why a clean automated check isn't proof that a site is accessible; why an alert has to be a new element to be read out twice; why a link to `#main` isn't harmless in a single-page app
- **Next task:** the last second checks (26 Dec), then Day 21, the Week 3 review

### 2026-12-25 (Day 19)
- **Built:** search and filters for the scheme list (kind of support, provider's jurisdiction, college, level, and hiding closed schemes), and a page for each scheme with its full rule, amounts, dates and sources (implemented, tested, and every page opened in a real browser: all 364 quotes from the API are shown)
- **Decided:** the college filter comes from the engine, not from a new list. It hides a scheme only if the rules already say no
- **Decided:** filters aren't in the address, because a search for "disability" would end up in logs and browser history. The cost is no shareable filtered link
- **Left out:** the blueprint's "prospective or current student" filter. It isn't in the Day 19 checklist
- **Learned:** how three-valued logic answers "could this ever fit?" for free; why a search on the start of words beats looking anywhere ("rent" is inside "parent")
- **Next task:** the last second checks (26 Dec), then Day 20, the mobile, keyboard and screen-reader review

### 2026-12-25 (Day 18)
- **Built:** result cards: whether applications are open, what the scheme is worth, what's still to check, the reasons with their official quotes, how to apply, and when it was checked (implemented, tested, and run from start to finish in a real browser)
- **Changed in the engine:** it now picks out the conditions that explain a result (`met` and `unmet`). A flat list told a student without children that they "failed" the limit for large families
- **Decided:** a scheme that didn't match is named at the bottom with what didn't fit, instead of only on its own page, because the answers are only known here
- **Decided:** schemes that need an exception get their own section, and closed ones come last in theirs
- **Caught by a test on the real rules:** I had claimed that removing the conditions behind a "no" always leaves no need for an exception. That's false, so the test now checks the narrower, true claim
- **Learned:** why "every condition" and "the reasons" are different lists; why a range of recorded amounts is honest and an estimate isn't
- **Next task:** the last second checks (26 Dec), then Day 19, a page for each scheme, with search and filters

### 2026-12-25 (Day 17)
- **Built:** "See my results" and "See results so far", which send the answers to `/evaluate`, and a results page with the schemes in groups (implemented, tested, and run from start to finish in a real browser)
- **Decided:** nothing is saved. The plan's "save assessment where appropriate" doesn't apply to a guest-only v1.0 (ADR 0001). Results stay in the tab's memory and are cleared when an answer changes
- **Checked for privacy:** the tests for "no answer in a log, a query or the address" covered only `/evaluate`. `/questions` has received answers since Day 16, so they now cover both. It passed
- **Learned:** why old results must be cleared when an answer changes; why a late reply has to be cancelled, or it pulls the student back to a page they left; why a failed request must change nothing, so trying again is safe
- **For Day 18:** a Dublin student sees Northern Irish loans as "only if an exception applies". They need their own section, below the real matches
- **Next task:** the last second checks (26 Dec), then Day 18, the results in full

### 2026-12-25 (Day 16)
- **Built:** the questionnaire: one question at a time, "Not sure" on every question, "Prefer not to say" on sensitive ones, a progress bar, and a page to check and change answers. Behind it, `POST /api/v1/eligibility/questions` (implemented, tested, and run from start to finish in a real browser)
- **Decided:** the engine chooses the next question, so no condition is copied into the website. The order was picked by simulating 120 made-up students: asking the basics first cut the average from 25 questions to 22, of 44 possible
- **Decided:** picking UCD or QUB fills in where the college is, instead of asking. If the two ever disagree, the college wins
- **Found on the way:** two questions showed code names (`roi`, `free_fees`) in their help text. Fixed
- **Learned:** why a skipped question must be left out and not sent as "no"; why changing an early answer has to drop later ones; why the browser's history may hold a position but not an answer
- **For Day 17:** 22 questions is long, so a student should be able to see results early. The API already handles missing answers
- **Next task:** the last second checks (26 Dec), then Day 17

### 2026-12-25 (Day 15)
- **Built:** the website's foundation: React, TypeScript, routing, layout, design tokens, and a scheme list from the real API, with loading and error handling (implemented, tested, and checked in a real browser at desktop and phone sizes). A `frontend` CI check
- **Checked:** the automated accessibility check (axe) found no problems on any page. That isn't the full keyboard and screen-reader review, which is Day 20
- **Decided:** plain CSS with design tokens, not Tailwind; React Router loads the data, with no extra library; TypeScript 5.9, because the type generator doesn't support newer versions. Reasons are in `frontend/README.md`
- **Learned:** why a single-page app has to move focus itself; why the site and API share one address; why a font from Google is a privacy question
- **Next task:** the last second checks (26 Dec), then Day 16, the questionnaire

### 2026-12-25 (Day 14)
- **Built:** the research validator now checks rules, question fields and fixed lists with the app's own models, instead of its own copies (implemented, tested). A new test reads every import and fails if a file breaks the dependency rule
- **Checked it isn't weaker:** 40,000 randomly broken copies of the real rules went through the old and new validators. Everything the old one refused is still refused, and the new one also catches misspelt keys and wrong types
- **Week 2 review, found and fixed:** `/schemes/%00` gave a 500 instead of a 404, because PostgreSQL refuses that character. Twelve malformed requests to the evaluate endpoint are now tests; all were already refused
- **Learned:** why two copies of a rule drift apart; why comparing old and new behaviour is safer than trusting a rewrite; one request, end to end (now in `docs/architecture.md`)
- **Also built:** CI refuses any edit to a published version file, except archiving it (issue 13; implemented, tested). That finishes Week 2, 16 days early
- **Next task:** the last second checks (26 Dec), then Day 15, the website

### 2026-12-25 (Day 13)
- **Owner did:** ran the API, database and loader on their own Windows machine, and got a 200 from the evaluate endpoint
- **Built:** the scheme catalogue: a filtered list, and one scheme with its amounts, dates, rules in plain English and sources (implemented, tested, and tried on a running server)
- **Decided:** a window says `open` only when the recorded dates show it. Otherwise it says `check`, because many windows have no stated opening date
- **Found on the way:** the quote behind "plus €4,950 for each other student" wasn't shown anywhere, and a fact could name an unpublished scheme. Both fixed and tested
- **Caught by CI:** the list order depended on the database server's language settings, so it differed between two computers. The query now names its own sort order, tested on both kinds of server
- **Learned:** why a hidden scheme and a missing one must give the same 404; why "today" needs a time zone when a deadline depends on it
- **For Week 3:** a result card needs the deadline next to it. The SUSI grant can match a student and still be closed
- **Next task:** the last second checks (26 Dec), then Day 14 (issue 12), one set of validation models and the Week 2 review

### 2026-12-25 (Day 12)
- **Built:** the question registry, `POST /api/v1/eligibility/evaluate`, and the grouping of results (implemented, tested, and tried on a running server: 13 explained results in about 12 ms)
- **Decided:** a development-only preview of verified records (`GRANTED_PREVIEW_VERIFIED`), because nothing is published yet and the website needs something to show. Production refuses to start with it. It isn't publishing, which is still the owner's decision
- **Decided:** a fact about the college is never asked for. If GrantEd doesn't hold it, it becomes something to check
- **Learned:** why the endpoint is a POST though it changes nothing; why a read-only transaction is stronger than a promise not to write; why reading every college is more private than looking one up
- **Next task:** the last second checks (26 Dec), then Day 13 (issue 11), the scheme catalogue

### 2026-12-25 (Day 11)
- **Built:** the eligibility engine: strict rule models, operators from fixed dictionaries, and `evaluate` (implemented, tested). The nine made-up students from the design give the designed results. 2,850 random part-filled forms against the 19 real rules never reversed a decided result
- **Checked the tests too:** five deliberate mistakes in the engine, such as counting a manual check as a yes, each made a test fail
- **Learned:** why every node is judged even after a "no"; how "could still matter" falls out of walking back down through UNKNOWN nodes; why Python's `True == 1` needs a guard
- **Next task:** the last second checks (26 Dec), then Day 12 (issue 10), the field registry and the evaluate endpoint

### 2026-12-25 (Day 10)
- **Owner said:** they work in Git Bash inside VS Code on Windows. Recorded in CLAUDE.md, and the README now has commands for it
- **Built:** `load_research.py`, which copies the research into PostgreSQL in one transaction (implemented, tested). Loaded for real into a local database: 15 schemes, 16 versions, 478 pieces of evidence, in under 2 seconds
- **Found on the way:** five records borrow another provider's year dates but didn't mark them as an interpretation, so they would have loaded as official. Fixed, and the validator now asks for the written judgement. No date, amount or rule changed
- **Learned:** why a load that can run twice is safer than one that must run once; why inserting before deleting needs uniqueness checked at commit; why one transaction isn't enough if a page runs several queries
- **Next task:** the last second checks (26 Dec), then Day 11 (issue 9), the rule models and `evaluate`

### 2026-12-25 (Day 9)
- **Owner decided:** commits, pushes, installs and migrations no longer ask for permission (`.claude/settings.json`). The blocked commands stay blocked
- **Built:** models for the 12 tables, the first migration, and 32 tests against a real PostgreSQL 16, including the 11 breaks tried by hand on Day 5 (implemented, tested). CI runs a PostgreSQL service
- **Found on the way:** four optional notes and `repayable` were in the records but had no column, so loading would have lost them. Added
- **Learned:** why a generated migration is still read line by line (Alembic left out the extension that the overlap rule needs); why two NULLs don't clash in a plain UNIQUE; why CI must fail, not skip, when its database is missing
- **Next task:** Day 10 (issue 8), load the research into PostgreSQL

### 2026-12-25 (Day 8)
- **Built:** FastAPI app factory, settings from environment variables, a health check, and logging that leaves out bodies, query strings, unknown paths and error messages (implemented, tested, and tried on a running server)
- **Learned:** why a crash message can leak an answer; why the app is built by a function and not a global; why a health check that says "up" shouldn't pretend to check the database
- **Next task:** Day 9 (issue 7), SQLAlchemy models and the first migration

### 2026-12-25 (verification handed to Claude)
- **Owner decided:** Claude verifies research, and works without stopping for routine steps. The owner is asked only about significant decisions, and still approves the launch
- **Built:** ADR 0010; validator rules for Claude's verification (implemented, tested); CLAUDE.md, README, PR template and skills updated
- **Learned:** why handing over a check should make the automatic checks stricter; why "verified by an AI" has to be said openly on the site
- **Also built:** 13 records verified. Reading them as the verifier found four rules that gave a firm "no" the sources don't support, now "ask the provider": a private college (`SCH-NI-SCL`), a student from the Republic (`SCH-NI-QUB-BURSARY`), a low income without a welfare payment (`SCH-ROI-1916`), and HAP on a child's tenancy (`SCH-ROI-RTC`, parent claim)
- **Found on the way:** the Rent Tax Credit law also rules out council landlords, which Revenue's page doesn't mention
- **Next task:** Day 8 (issue 6); the last second checks on 26 Dec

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
