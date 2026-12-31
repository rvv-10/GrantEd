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
│       └── 2026.yaml     # one file per tax year or academic year (e.g. 2026-27.yaml). 2026.2.yaml corrects it
└── notes/                # free-form working notes; never loaded into the app
```

The shape of every file and its fixed lists (category, benefit type, amount type…) are in `docs/database.md`. The fields a rule may use are in `docs/fields.md`.

## Rules

1. Every condition, amount and date cites a source id from `sources.yaml`, with a locator and a short verbatim quote.
2. **No blanks.** Every required field holds a value or one of these markers (ADR 0004):
   - `not_researched`: nobody has looked yet
   - `unknown`: looked, but couldn't determine it. Must list a question from `questions.yaml`.
   - `not_stated`: the official source doesn't publish it
   - `not_applicable`: the field doesn't apply. When nobody has to apply for a scheme, both dates say this and `applies_to` is `No application needed`

   A rule's `note` reaches students only if it has a `note_source`, with its own source and quote. Without one, it's for whoever checks the record.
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
5. A published version file is never edited, except to change `publication_status` to `archived`. A correction is a new version file. CI refuses anything else (`backend/scripts/check_published.py`). How to do it is under "Correcting a published record".
6. Tier-3 sources (news, forums) can help you discover a scheme, but never verify one.

## Correcting a published record

`2026-27.2.yaml` corrects `2026-27.yaml`, and `2026-27.3.yaml` corrects that one.

1. Copy the published file to the next number, with `publication_status: unpublished`, no `publication` block, and a `change_summary` that says what changed and why.
2. Correct the copy and verify it, like any record.
3. When the owner says it can be published, set it to `published`, and the old file to `archived`, in the same PR.

Until step 3, students see the published file, and the draft isn't on the admin page. If the mistake could cost someone money, archive the old file at once: the scheme then disappears until the correction is published. An unpublished file is simply edited. CI checks all of this.

## When an official page changes

`backend/scripts/check_sources.py` reads the pages again every day and keeps one GitHub issue, labelled `source-changed`, with the ones that need a look. It never changes a record. For each page on the list:

1. Read the page, and compare it with every fact that cites it. A missing quote comes first.
2. Add a check to that source in `sources.yaml`, with the new hash and `change`: `none_to_facts`, `facts_changed`, or `under_review` if it needs more work. If only a menu changed, use the hash without menus (`fingerprints` in the script gives both), and the menu won't bring the page back.
3. If a fact changed, correct the record. A published version is never edited: see "Correcting a published record".

After the merge, the next run takes the page off the list, and closes the issue when nothing is left. A notice that will go away by itself, such as holiday opening hours, can be left alone.

It can't see everything:

- An archived file is history, so its quotes aren't looked for.
- 27 pages are on sites that refuse automatic visits, or were read from a copy the owner saved. Those need a new copy, by hand.
- A page that nothing quotes is only mentioned in the log of the run.
- New schemes, and new pages, still have to be looked for.
