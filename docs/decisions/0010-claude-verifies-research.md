# ADR 0010: Claude verifies research; the owner approves the launch

- **Status:** Accepted (owner decision, 2026-12-25)
- **Date:** 2026-12-25
- **Supersedes:** ADR 0006 for `verified`, and the owner's final review in ADR 0005. For this project it also replaces two lines of the blueprint: "Review the record manually" and "It must not publish extracted eligibility rules without human review" (§6.7), as far as verification goes. ADR 0006 still covers `published`
- **Revisit when:** a second person joins, a wrong rule reaches students, or GrantEd is promoted beyond a portfolio project

## Context

Under ADRs 0005 and 0006, Claude did the research and the owner verified each record. On 25 December, 14 records were waiting for the owner. They decided to hand the step over: "Let's remove the requirement for me to manually verify sources. I want you to take ownership of the research and verification process, using reliable sources and recording the supporting evidence yourself."

They also asked to be stopped only for significant decisions about scope, architecture or direction.

## Decision

### Claude may set `verified` when all of these are true

| # | Condition | Enforced by the validator |
| --- | --- | --- |
| 1 | Every cited source was read twice, at least 24 hours apart, and every quote was still there the second time | Two check dates. The hours and the quotes are Claude's to confirm |
| 2 | Every fact cites a tier-1 source | Yes |
| 3 | No cited source has a change still `under_review` | Yes |
| 4 | Nothing is `not_researched`, and no blocking question is unresolved | Yes |
| 5 | Every `interpretation` has a written judgement: what was decided and why | Yes |

The version file records it:

```yaml
verification_status: verified
verification:
  verified_by: claude
  verified_on: 2026-12-25
  judgements:
    - about: [second_home_for_course]      # condition ids, or a short name for another fact
      decision: What the record does, and why that's the safest reading of the source.
```

Claude may also resolve research questions, with `reviewed_by: claude`.

### When a source is unclear or two sources disagree

- Never give a firm yes or a firm no that rests on the unclear part. Use a `manual` node, so the student is told who decides.
- If the choice only affects a figure, use the more specific or newer official source, and say so in the note.
- If no official source settles it, the record stays `awaiting_verification` with an open question. Claude doesn't lower the bar to finish it.

### What stays with the owner

- **The launch.** `published` still needs the owner's words (ADR 0006), because it puts eligibility information in front of real students. One message can cover every verified record.
- Changes to v1.0 scope, the end date, or an accepted architectural decision.

## Alternatives considered

1. **Keep the owner's sign-off for each record.** Rejected by the owner. It was the only step holding up 14 finished records.
2. **Drop verification and publish after one check.** Rejected. The second read found real gaps in seven records.
3. **Hand over publishing as well.** Not done. The owner asked about sources and verification, and one approval before launch costs very little.

## Consequences

**Positive**

- Research no longer waits for anyone, and each judgement is written next to the rule it affects.
- The validator now checks more than it did for an owner's sign-off (rows 2, 3 and 5 are new).

**Negative and honest limits**

- **The checking is no longer independent.** The same AI drafts, checks and verifies, so it can misread a rule the same way twice. ADRs 0005 and 0006 rejected this option for that reason. The two reads, the tier-1 rule and the written judgements lower the risk but don't remove it.
- So `verified` means "matched twice to official pages by Claude", not "confirmed by a person" or "confirmed by the provider". The README and the website must say so, and every result must link to its official source.
- Owner verification still works: `verified_by: owner`, with their words copied, as in ADR 0006.

## Follow-up

- [x] Validator, tests, CLAUDE.md, README, PR template and skills updated.
- [ ] Verify the 14 waiting records, one judgement at a time.
- [ ] Week 3: the results page says how records are checked, and links every rule to its source.
