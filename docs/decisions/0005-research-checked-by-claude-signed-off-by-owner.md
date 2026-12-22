# ADR 0005: Claude researches and checks sources; the owner signs off; research tracking moves into Git

- **Status:** Accepted (owner decision, 2026-12-22)
- **Date:** 2026-12-22
- **Supersedes:** in ADR 0002, the research spreadsheet as the triage tool, and the owner doing the 24-hour re-check alone
- **Revisit when:** someone other than the owner reviews research, or a source can't be checked automatically at scale

## Context

The owner hasn't personally checked any source. They want Claude to do the research and source checking wherever possible, and to keep their own part as a quick final review.

Two facts shape how that can work:

- **Claude can't edit the Google Sheet.** The research spreadsheet ("GrantEd — Research Database Template") is reachable only as an uploaded export.
- **The 14 Nov spreadsheet entries weren't checked by anyone.** The three `last_checked = 2026-11-14` dates record when the assistant that wrote the foundation plan read those pages. No evidence was kept (review finding B6).

The project's non-negotiable rule stays: an AI never publishes eligibility facts without human review (blueprint §6.7). The owner, and only the owner, sets `verified` (CLAUDE.md).

## Decision

### Who does what

| Step | Who | What gets recorded |
| --- | --- | --- |
| Find sources and read them | Claude | Each source's `publication_date` (or `not_stated`), plus a check entry: `{date, by: claude, content_hash}` |
| Extract each condition, amount and date | Claude | Source id, locator (heading or paragraph), a **short verbatim quote**, and `basis: official` or `interpretation` |
| First check, then draft | Claude | Version at `researching` |
| Re-check at least 24 hours later | Claude | Fetch again. Confirm each quote is still on the page, and compare hashes. Add a second check entry. Set `awaiting_verification`. |
| Final review | **Owner** | Open each link, search the page for the quote, look only at the flagged items, then set `verified` in the PR. Record `{date, by: owner}`. |

### Claude always flags these for the owner's review

1. A source Claude couldn't fetch: blocked host, login, scanned PDF or broken link.
2. Any fact whose `basis` is `interpretation` rather than a quoted rule.
3. Any fact supported only by a tier-2 or tier-3 source.
4. Any figure that changed between Claude's two checks, or that two sources state differently.
5. Anything Claude marked `unknown`.

The PR description lists only these. Everything else is a quote-match check, so the owner's review stays quick.

### Where research is tracked

The spreadsheet is **frozen** as a snapshot from 14 Nov 2026. Triage and registers move into Git, so the work Claude does is recorded, reviewable and validated:

- `research/inventory.yaml`: the scheme triage list (ADR 0004 triage status)
- `research/sources.yaml`: the source register, with a `checks` history instead of a single `last_checked` date
- `research/questions.yaml`: open research questions. This is the only copy; `docs/progress.md` points to it (review finding A7).

Values copied from the snapshot that no one has checked are migrated as `not_researched`, with no check entries.

## Alternatives considered

1. **Keep the owner doing all the checking (ADR 0002 as written).** Rejected by the owner.
2. **Claude checks and sets `verified` itself.** Rejected. It breaks the human-review rule. AI checking AI output isn't independent.
3. **Keep the spreadsheet as the triage tool, with Claude producing exports to re-import.** Rejected. Manual round-trips drift, there's no review step, and two copies of the sources would exist.

## Consequences

**Positive**

- The owner's time goes into a short, focused review instead of reading every source.
- Every fact carries a quote and a check history, so provenance is clear: `by: claude` versus `by: owner`.
- One place for research state, validated by CI.

**Negative and honest limits**

- Claude's 24-hour re-check catches page changes and copying errors. It **does not** catch Claude misreading a rule the same way twice. The owner's quote check, plus reviewing every `interpretation` item, is the independent safeguard.
- Claude can check only sites this session's network allows. Anything else is flagged.
- The spreadsheet's `Dropdown options` helper no longer constrains values. The validator (Week 2) takes over that job.

## Follow-up

- [ ] Allow the official source hosts in this cloud environment's network settings, so Day 2 can run.
- [ ] Week 2: the validator checks that every fact has a quote and locator, and that `verified` versions have an owner check entry.
