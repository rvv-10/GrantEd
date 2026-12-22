# ADR 0009: Income is a band, and a limit can grow with the household

- **Status:** Accepted (22 Dec 2026). The owner approved income bands as intervals (R6, ADR 0007). Claude settled the details below under the owner's instruction to handle the scheme research alone. They're on the owner's review list, and nothing is coded in the engine yet.
- **Date:** 2026-12-22
- **Supersedes:** none
- **Revisit when:** a scheme's limit depends on something this can't express, such as a sliding scale

## Context

The remaining schemes test household income. SUSI's limits rise with the number of dependent children, and again for each other person in the household who is in college. For the smallest grant in 2026/27:

| Dependent children | Limit | For each other student |
| --- | --- | --- |
| Fewer than 4 | €120,000 | + €4,950 |
| 4 to 7 | €131,520 | + €4,950 |
| 8 or more | €142,570 | + €4,950 |

Three problems follow:

1. Students often know roughly what their household earns, not the exact figure. GrantEd shouldn't push them for one.
2. A fixed list of income bands (Q-005) can't fit. With two other students in college, the €120,000 limit becomes €129,900, which no fixed band edge matches.
3. Writing every combination into a rule means a branch per child group per number of students, with no natural end.

## Decision

1. **A `money` field type**, in whole euro or whole pounds. The answer is a band `[low, high)`: at least `low`, and less than `high`. An exact figure `x` is the band `[x, x + 1)`. The top band has no upper end.
2. **A comparison is only certain when the whole band agrees.** For `less_than L`: TRUE if `high ≤ L`, FALSE if `low ≥ L`, otherwise UNKNOWN. The other three order operators follow the same idea. `equals` and `in` aren't allowed on money.
3. **A limit may carry an `increase`:** an amount added for each unit of a whole-number field.

   ```yaml
   operator: less_than
   value: 120000
   increase:
     amount: 4950
     for_each: other_household_students
   ```

   If that field isn't answered, the limit is *at least* 120,000. So an income under it is TRUE, and anything else is UNKNOWN.
4. **Child groups are written as steps upwards**, not as separate groups: "under the basic limit, **or** 4 or more children and under the higher limit, **or** 8 or more and under the highest". Limits only rise, so it means the same as SUSI's table, and most students never need the children question.
5. **Band edges are worked out, never listed.** The form asks about children and other students first, then builds the bands from the limits in the recorded rules for that household. A band can't straddle a limit that applies to the student.

## Alternatives considered

- **Ask for the exact income.** Rejected as the only way: many students don't know it. It stays as an option.
- **A fixed list of bands.** Rejected: see problem 2. A band that straddles a limit gives UNKNOWN, so students near a limit could never get an answer.
- **One branch for each number of other students.** Rejected: 12 or more near-identical conditions a scheme, each with the same quote, is hard to check and easy to get wrong.
- **Formulas in rules, such as `"120000 + 4950 * n"`.** Rejected. That needs an expression parser, which is close to the `eval` CLAUDE.md forbids. `increase` is plain data with one fixed meaning.

## Consequences

**Positive**

- UNKNOWN still never becomes TRUE, and a rough answer is enough unless the student is close to a limit.
- Next year's limits change the bands without any code change.

**Negative**

- The engine gets one more feature to build and test (issue 9 or 10).
- The form has to ask two questions before income, and must be able to list the limits in the published rules.
- "Household income" means slightly different things to different schemes. SUSI counts *reckonable* income, which leaves some payments out. A student just over a limit may still qualify, so results near a limit must say so.

## Follow-up

- [x] `docs/fields.md`, `docs/eligibility-engine.md`, `docs/database.md`; validator checks and tests.
- [ ] Week 2: `money` answers, `increase` and band edges in the engine, with tests at, below and above each limit.
