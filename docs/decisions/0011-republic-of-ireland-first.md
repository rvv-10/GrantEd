# ADR 0011: Open in the Republic of Ireland first

- **Status:** Accepted
- **Date:** 2026-12-31
- **Supersedes:** none. It narrows the launch in the blueprint, which covers both parts of the island
- **Revisit when:** GrantEd has run in the Republic for a while, and someone living in the UK can act as its representative there

## Context

GrantEd was built for students in the Republic of Ireland and Northern Ireland. The legal assessment (`docs/compliance.md`) found that aiming at people in Northern Ireland very likely brings UK GDPR with it. That probably means a representative living in the UK, a yearly fee and a complaints process with fixed times. It's a lot of law for 7 of 132 schemes.

The owner decided on 31 December 2026: "GrantEd will initially launch exclusively in the Republic of Ireland."

## Decision

- **Only the Republic's schemes are shown.** `backend/app/core/coverage.py` says where GrantEd is open, and the one query that finds a scheme reads it. So a Northern Irish scheme isn't in the list, the results, the questions or behind a direct link.
- **Two Trinity scholarships wait too** (Ekenhead and Titanic Belfast). They're only for students who live in Northern Ireland.
- **Queen's isn't offered as a college.** Questions that only Northern Irish schemes need, such as income in pounds, disappear by themselves, because the engine asks only what a visible rule needs.
- **The website says so,** and points people from the North to Student Finance NI.
- **Nothing is deleted.** The records, their tests, the daily check of their official pages and the admin page stay as they are.

Where someone lives or studies can still be Northern Ireland, because SUSI's own rules ask. A student from the Republic at a college in the North can get SUSI's maintenance grant.

## Alternatives considered

1. **Open in both and meet UK law.** Rejected by the owner for now. It needs money and a person in the UK.
2. **Delete the Northern Irish records.** Rejected. They're verified, and the work would have to be done twice.
3. **Leave those schemes unpublished.** Rejected. It works, but a preview would still show them, and the college list and the wording wouldn't follow.
4. **Block visitors from the UK.** Rejected. It needs their location, it's easy to get wrong near the border, and the law looks at who a site is meant for, not who can open it.

## Consequences

**Positive**
- One set of laws to meet, one regulator, and no yearly fee.
- Fewer questions, and no pounds.

**Negative**
- A student from the North who studies in the Republic gets no help with their Student Finance NI loans.
- It isn't certain that UK law no longer applies: someone in Northern Ireland can still open the site. We no longer aim at them, which is what the law asks about [UK GDPR Article 3(2)]. A qualified person would have to confirm it.

**To open in the North later:** change `coverage.py`, put back the wording, and settle findings 4 to 6 in `docs/compliance.md`. A test already turns it on and checks that everything comes back.
