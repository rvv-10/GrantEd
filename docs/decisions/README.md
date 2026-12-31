# Architecture Decision Records

An ADR records one significant decision: the context, what was decided, the alternatives, and the consequences. ADRs are never rewritten after acceptance. A changed decision gets a new ADR that supersedes the old one.

| ADR | Decision | Status | Date |
| --- | --- | --- | --- |
| [0001](0001-guest-only-stateless-v1.md) | Guest-only, stateless assessment for v1.0 | Accepted | 2026-11-17 |
| [0002](0002-research-records-yaml-in-git.md) | Research records as YAML in Git, approved by PR | Accepted | 2026-11-17 |
| [0003](0003-defer-redis-rq-and-terraform.md) | Defer Redis/RQ and Terraform to v1.1 | Accepted | 2026-11-17 |
| [0004](0004-record-status-and-missing-values.md) | Record status model and explicit missing-value markers | Accepted | 2026-12-22 |
| [0005](0005-research-checked-by-claude-signed-off-by-owner.md) | Claude researches and checks sources; owner signs off; tracking moves into Git | Accepted | 2026-12-22 |
| [0006](0006-claude-records-owner-verification.md) | Claude records the owner's verification, on the owner's explicit confirmation | Accepted | 2026-12-22 |
| [0007](0007-database-design.md) | Database design: history from source checks, one evidence row per fact, and the plan's R4–R9 | Accepted | 2026-12-22 |
| [0008](0008-manual-checks-are-unknown-with-a-reason.md) | Manual checks are UNKNOWN, and the engine says why | Accepted | 2026-12-22 |
| [0009](0009-income-as-bands-with-household-limits.md) | Income is a band, and a limit can grow with the household | Accepted | 2026-12-22 |
| [0010](0010-claude-verifies-research.md) | Claude verifies research; the owner approves the launch | Accepted | 2026-12-25 |
| [0011](0011-republic-of-ireland-first.md) | Open in the Republic of Ireland first | Accepted | 2026-12-31 |
| [0012](0012-answers-wait-in-the-students-browser.md) | Answers wait in the student's own browser | Accepted | 2026-12-31 |
| [0013](0013-answers-last-for-the-session.md) | Answers last for the session only | Accepted | 2026-12-31 |
| [0014](0014-portfolio-piece-first.md) | A portfolio piece behind a password first | Accepted | 2026-12-31 |

ADR 0002 is partly superseded: by 0004 (merging is not verification), by 0005 (spreadsheet frozen; who does the re-check) and by 0007 (no stored change events or review tasks). ADRs 0004 and 0005 are partly superseded by 0006: the owner still decides `verified` and `published`, but Claude may record that decision. ADR 0010 then hands `verified` to Claude, so ADR 0006 now covers only `published`. ADR 0001 is partly superseded by 0012: the student's own browser may keep a copy of the answers. The server still never does. ADR 0013 then limits that copy to the tab's session. The question it left open was settled the same day: the owner kept matching on the server.

## Template

Copy this into `NNNN-short-title.md`:

```markdown
# ADR NNNN: Title

- **Status:** Proposed | Accepted | Superseded by ADR NNNN
- **Date:** YYYY-MM-DD
- **Supersedes:** none
- **Revisit when:** the condition that would reopen this

## Context
What problem or force makes a decision necessary?

## Decision
What we will do, stated plainly.

## Alternatives considered
Each option, and why it was not chosen.

## Consequences
Positive, negative, and what still applies.

## Follow-up
- [ ] Tasks this decision creates.
```
