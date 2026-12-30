# Eligibility engine

**Status: implemented and tested (Day 11, 25 Dec 2026).** `POST /api/v1/eligibility/evaluate` uses it (Day 12). The code is in `backend/app/eligibility/`:

| File | What it holds |
| --- | --- |
| `truth.py` | TRUE, FALSE, UNKNOWN and how they combine |
| `rules.py` | What a rule may look like, as Pydantic models |
| `operators.py` | The fixed dictionaries of operators, and money bands |
| `bands.py` | Which income bands to offer, split at the limits that still matter |
| `evaluate.py` | `evaluate`, which judges the tree and explains the result |

## What it is

```python
evaluate(profile, rule, as_of) -> Evaluation
```

A **pure function**: the same inputs always give the same result. It has no database, HTTP, clock, randomness or logging, and it imports nothing else from `app/`. A test enforces that. An LLM never takes part (CLAUDE.md).

| Input | What it is |
| --- | --- |
| `profile` | The student's answers, already checked against `docs/fields.md`. A skipped or "Not sure" question is simply absent |
| `rule` | One claimant's rule tree from a scheme version |
| `as_of` | The date to judge by. Passed in, because an engine that reads the clock can't be tested for a fixed day. No operator uses it yet |

## Three values, not two

A student can skip any question, so "false" and "we don't know" must stay different. This is Kleene's three-valued logic.

| `and3` | TRUE | FALSE | UNKNOWN |
| --- | --- | --- | --- |
| **TRUE** | TRUE | FALSE | UNKNOWN |
| **FALSE** | FALSE | FALSE | FALSE |
| **UNKNOWN** | UNKNOWN | FALSE | UNKNOWN |

| `or3` | TRUE | FALSE | UNKNOWN |
| --- | --- | --- | --- |
| **TRUE** | TRUE | TRUE | TRUE |
| **FALSE** | TRUE | FALSE | UNKNOWN |
| **UNKNOWN** | TRUE | UNKNOWN | UNKNOWN |

`not3` swaps TRUE and FALSE, and leaves UNKNOWN alone.

So `and3(TRUE, UNKNOWN, FALSE)` is FALSE: one failed condition settles it, whatever the missing answer turns out to be.

**Guards in the code.** Python treats an ordinary enum member as true, so `if result:` would let UNKNOWN through. `Truth` raises an error there instead. The functions also reject plain `True`, `False` and `None`.

## Rule format

A rule is a tree. Each node is an object with **exactly one key**, the same in YAML, JSONB and Python:

| Node | Contents | Result |
| --- | --- | --- |
| `all` | two or more nodes | `and3` of its children |
| `any` | two or more nodes | `or3` of its children |
| `not` | one node | `not3` of its child |
| `condition` | `id`, `plain_english`, `field`, `operator`, `value`, plus evidence; `increase` for some money limits | the operator's answer, or UNKNOWN if the field is absent |
| `manual` | `id`, `plain_english`, `kind`, plus evidence | always UNKNOWN |

Evidence is `basis`, `source`, `locator` and `quote`. Ids are unique within a version. `rule_schema_version` is 1.

Rules are data. `parse_rule` checks one with Pydantic models, and the loader runs it before storing a rule. A node with no key, two keys, an unknown key or an unknown operator is rejected. Nothing is ever run with `eval` or `exec`.

A full example is `backend/tests/fixtures/rent_tax_credit_2026.json`.

## Operators

A fixed dictionary maps each name to a function. A name that isn't in it is rejected when the rule loads.

| Operator | Works on | True when the answer… |
| --- | --- | --- |
| `equals`, `not_equals` | any type | is, or isn't, the value |
| `in`, `not_in` | any type; the value is a list | is, or isn't, in the list |
| `less_than`, `less_than_or_equal`, `greater_than`, `greater_than_or_equal` | integers and money | compares that way |

**The missing-value rule:** if the field isn't in the profile, the condition is UNKNOWN, for every operator. That includes `not_equals` and `not_in`: "not answered" isn't the same as "different".

The plan also listed `exists` and `missing`. They're left out: no rule uses them, and `missing` would turn an unanswered question into TRUE.

## Money (ADR 0009)

A `money` answer is a band `[low, high)`: at least `low`, less than `high`. An exact figure `x` is `[x, x + 1)`. A comparison is only certain when the whole band agrees:

| Income band | `less_than 58470` |
| --- | --- |
| €50,840 to €58,470 | TRUE |
| €58,470 to €64,315 | FALSE |
| €55,000 to €60,000 | UNKNOWN, because it straddles the limit |

A limit may have an `increase`, for example €4,785 `for_each` other student in the household. With two, €58,470 becomes €68,040. If that question is unanswered, the limit is *at least* €58,470: an income under it is TRUE, and anything else is UNKNOWN.

If the income is known but the limit isn't, the engine reports the `for_each` field as `unanswered`. If the band straddles the limit, it reports the income field, and the form can ask for a closer figure. If neither is answered, it reports both.

## Manual checks: unknown, and why

Some requirements can't be checked by asking the student. The engine never guesses them: a `manual` node is UNKNOWN. On its own that isn't enough, because a student who fits every rule would be told "more information needed" with nothing left to answer. So the engine also reports **why** a result is unknown.

- `unanswered`: fields whose answer could still matter
- `manual_checks`: manual nodes that could still matter
- `met`: conditions that hold, and that the result rests on
- `unmet`: conditions behind a no, or behind needing an exception

"Could still matter" means the node is UNKNOWN and so is every node above it. In a branch already settled as TRUE or FALSE, nothing is reported, so the student is never asked a pointless question.

Each manual node has a `kind`:

- **`check`**: an ordinary requirement someone else confirms, e.g. "your tenancy is registered"
- **`exception`**: another way in for people who don't meet the usual rule, e.g. refugee status

## What the student sees

| Engine result | Shown as |
| --- | --- |
| TRUE | **Likely eligible** |
| TRUE, but the scheme is `discretionary` | **Potentially eligible**: places or funds are limited, so the provider decides |
| UNKNOWN with something `unanswered` | **More information needed**, naming the questions |
| UNKNOWN with only `manual_checks` | **Potentially eligible**: the provider decides. If the answer would be no without an `exception`, "only if an exception applies" |
| FALSE | **Didn't match**: named at the bottom of the results, with what didn't fit |
| A no, but a euro less of income would change it | **Over the income limit** (`near_limit`): shown in full, with advice to ask the provider |
| It fits, but every window has closed | **Fits you, but closed**. The website works this out from the dates |
| FALSE from the college alone | Left out, and only counted (`elsewhere`) |

The engine returns the values. Choosing the group is the `assessment` module's job, because `discretionary` belongs to the scheme, not the rule. So does turning a missing fact about the college into a question ("which college?") or, if GrantEd doesn't hold the fact, into a check. Every result says it isn't an official decision.

### Tried on the real rules

| Made-up student | Result |
| --- | --- |
| Rent Tax Credit: every answer fits | Potentially eligible |
| Rent Tax Credit: skipped the Income Tax question | More information: Income Tax |
| Rent Tax Credit: gets HAP | Not matched |
| Rent Tax Credit: the landlord is their aunt | Potentially eligible |
| Rent Tax Credit: nothing answered | More information: all 8 questions |
| SFNI loan: NI student, every answer fits | Potentially eligible |
| SFNI loan: never lived in NI or the UK | Potentially eligible, only if an exception applies |
| SFNI loan: skipped where they normally live | More information: where they live |
| SFNI loan: studies in NI, nothing else answered | Not matched |

These are automated tests, in `test_real_rules.py`. The same file gives every recorded rule 150 random part-filled forms and checks two promises: a decided result stays the same whatever the skipped answers turn out to be, and answering a question the engine didn't ask for never changes anything.

`test_example_students.py` gives every rule its own made-up students, with the results worked out from the official quotes. It then gets each requirement slightly wrong, one at a time, and fails if no student's result changes. **A new condition needs a student who meets it and one who doesn't.**

## Explanations

The engine evaluates **every** node, even once the result is settled, so a student can see every reason and not just the first. Each condition and manual check gives the values below, plus its `kind`, whether it `could_matter` and the fields it's `missing`:

```json
{
  "id": "no_state_housing_support",
  "result": "FALSE",
  "plain_english": "You don't get HAP, Rent Supplement or the Rental Accommodation Scheme.",
  "basis": "official",
  "source": "SRC-REV-RTC-ALL",
  "locator": "Supported tenant",
  "quote": "You cannot claim the Rent Tax Credit if you are a ‘supported tenant’."
}
```

The plan had separate "pass" and "fail" wording. One `plain_english` line plus the result says the same thing with less text to research and keep correct. An explanation never includes the student's answer, so it can't leak into a log.

### Which explanations are reasons

Every condition is judged, but not every one explains the result. SUSI's rule has a higher income limit for larger families. A student with no children fails "4 or more children", and that has nothing to do with their grant if they're under the basic limit. So the engine picks out two shorter lists, `met` and `unmet`:

| Group | Result | What explains it |
| --- | --- | --- |
| `all` | FALSE | The parts that are FALSE |
| `any` | TRUE | The parts that are TRUE |
| `any` | FALSE | The closest way in: the one with the fewest conditions unmet, then the fewest still UNKNOWN. Ties are all named, except a higher limit for a group the student isn't in, such as families with 8 children |
| either | anything else | Every part that isn't FALSE |

If a student needs an exception, `unmet` is worked out as if no exception applied, so it names what they need the exception for. A test on every real rule removes the `unmet` conditions and checks that the "no" is gone.

### One mark for each line

A scheme's page has one line for each requirement, so the reply marks each one, in the same order (`lines`):

| Mark | When |
| --- | --- |
| `yes` | The line is TRUE |
| `no` | The line is FALSE |
| `open` | UNKNOWN, and an answer would settle it |
| `ask` | UNKNOWN, and only the provider or the college can settle it |

The engine keeps the shape of the rule tree in its `outcome`, and the `assessment` module turns it into marks. The website matches them to the lines it shows, and never judges a rule.

## Errors

| Problem | What happens |
| --- | --- |
| Answer missing | UNKNOWN |
| Answer of the wrong type, or not an allowed value | Rejected before the engine runs, with a clear message. Never turned into UNKNOWN, which would hide a bug |
| Broken rule | Rejected in CI, and again on load, by the same models. It never reaches a student |

## Known limits

- **A condition inside `not` shows its own result.** Inside `not`, TRUE counts against the student, which would read oddly on the page. No recorded rule uses `not` (they use `not_equals` or `not_in`), so this can wait until one does.
- **It can ask one question too many.** For the Rent Tax Credit, "it's your only home" or "it's a second home for an approved course" covers every student on an approved course. The logic treats the two parts separately, so it still asks about the first. That's safe, only slightly longer.
- **One scheme can't look at another's result.** "Not if SUSI covers the same cost" is a note on the card in v1.0 (R7). The SFNI loan has a manual check that always applies, so it can never show as "Likely eligible" to a SUSI student.
