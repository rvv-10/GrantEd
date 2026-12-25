# Research data

This folder is the **source of truth** for every scheme GrantEd shows (ADR 0002). The database is a copy loaded from here. Never edit the database by hand.

Claude does the research, the source checking and the verification (ADR 0010). The owner approves the launch. The old research spreadsheet is a frozen snapshot from 14 Nov 2026.

## Layout

```
research/
├── inventory.yaml        # scheme triage list: discovered / researching / recorded / dropped (never loaded)
├── sources.yaml          # register of official sources (SRC-… ids), each with a check history
├── questions.yaml        # open research questions (Q-… ids): the only copy
├── organisations.yaml    # who runs schemes, publishes sources or is a college (ORG-… ids)
├── institutions.yaml     # higher-education providers + research checklist (from Day 4)
├── award_screening.yaml  # which awards NI and ROI students can get, with evidence (triage only)
├── schemes/
│   └── sch-roi-rtc/      # one folder per scheme, named by scheme id (from Day 3)
│       ├── scheme.yaml   # permanent identity: name, organisation, category, benefit type
│       └── 2026.yaml     # one file per tax year or academic year (e.g. 2026-27.yaml)
└── notes/                # free-form working notes; never loaded into the app
```

The shape of every file and its fixed lists (category, benefit type, amount type…) are in `docs/database.md`. The fields a rule may use are in `docs/fields.md`.

## Rules

1. Every condition, amount and date cites a source id from `sources.yaml`, with a locator and a short verbatim quote.
2. **No blanks.** Every required field holds a value or one of these markers (ADR 0004):
   - `not_researched`: nobody has looked yet
   - `unknown`: looked, but couldn't determine it. Must list a question from `questions.yaml`.
   - `not_stated`: the official source doesn't publish it
   - `not_applicable`: the field doesn't apply
3. Status is three separate fields (ADR 0004):
   - triage, in `inventory.yaml`
   - `verification_status` (`researching` → `awaiting_verification` → `verified`)
   - `publication_status` (`unpublished` → `published` → `archived`)

   "Expired" and "open" are never stored. They are worked out from dates.
4. Claude sets `verified` once every cited source has been read twice, at least 24 hours apart, every fact is on a tier-1 source, and every `interpretation` has a written judgement (ADR 0010):

   ```yaml
   verification_status: verified
   verification:
     verified_by: claude
     verified_on: 2026-12-25
     judgements:
       - about: [second_home_for_course]   # condition ids, "closing dates", or another fact's name
         decision: What the record does, and why.
   ```

   `published` still needs the owner's own words, with `published_by: owner` (ADR 0006). If no official source settles a point, the record stays `awaiting_verification` with an open question.

   `python backend/scripts/validate_research.py` enforces these rules, and CI runs it on every PR.
5. A published version file is never edited, except to change `publication_status` to `archived`. A correction is a new version file. CI refuses anything else (`backend/scripts/check_published.py`).
6. Tier-3 sources (news, forums) can help you discover a scheme, but never verify one.
