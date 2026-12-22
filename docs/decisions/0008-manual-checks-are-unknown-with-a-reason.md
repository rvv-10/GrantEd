# ADR 0008: Manual checks are UNKNOWN, and the engine says why

- **Status:** Accepted (owner approval, 2026-12-22)
- **Date:** 2026-12-22
- **Supersedes:** in the foundation plan (not in this repo), "TRUE plus any Manual node means potentially eligible", and the `exists` and `missing` operators
- **Revisit when:** a real rule gives a result this can't express

## Context

Every rule recorded so far contains something GrantEd can't check by asking the student, such as whether a tenancy is registered. The plan never said what such a node evaluates to (review finding C5), and CLAUDE.md says UNKNOWN is never treated as TRUE.

The options were tried on the real Rent Tax Credit and SFNI loan rules.

## Decision

1. **A `manual` node is always UNKNOWN.**
2. **The engine reports why a result is UNKNOWN:** which unanswered fields and which manual checks could still change it.
3. **The results page uses the reason.** Something unanswered gives "More information needed". Only manual checks left gives "Potentially eligible".
4. **Each manual node has a `kind`:** `check`, or `exception` for another way in. Someone who fits only through an exception is told so.
5. **No `exists` or `missing` operators.** `missing` would turn an unanswered question into TRUE.
6. **Scheme relationships stay card notes in v1.0** (finding C6).

## Alternatives considered

| Option | What went wrong on real rules |
| --- | --- |
| Manual = TRUE | The SFNI loan accepts "UK or Irish and lives in NI" **or** a manual exception. TRUE made that pass for a student who had never lived in NI |
| Manual = UNKNOWN, no reason | A student who fits every rule gets "More information needed" forever |
| Evaluate twice, with manual as TRUE and as UNKNOWN, then compare | A student who skipped the residence question was told the provider decides, instead of being asked |

## Consequences

**Positive:** UNKNOWN is never TRUE, with no special cases. Students are asked only questions that matter. It takes one pass.

**Negative:** because every recorded rule has a manual check, few schemes will ever show "Likely eligible". That's honest, but the results page must make "Potentially eligible" useful by saying what to check and with whom. Whoever records a rule must also choose the right `kind`.

## Follow-up

- [x] `kind` on every manual node; validator requires it and rejects the two operators.
- [ ] Week 2: rule models, operators and `evaluate`, with the nine examples in `docs/eligibility-engine.md` as tests.
