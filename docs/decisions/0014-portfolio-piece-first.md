# ADR 0014: A portfolio piece behind a password first

- **Status:** Accepted
- **Date:** 2026-12-31
- **Supersedes:** none. It puts off the launch to students in ADRs 0010 and 0011
- **Revisit when:** the owner wants real students to use GrantEd

## Context

Opening to students means handling real answers about income, family and disability. The law then asks who's responsible for them (GDPR Article 13(1)(a)), and that's the owner in person. The owner doesn't want their name on the site. They also have to accept an impact assessment and other documents, and keep reading a mailbox (`docs/launch-checklist.md`).

GrantEd is a portfolio project, and an interviewer needs none of that to try it. The owner decided on 31 December 2026: "keep it as a portfolio piece behind a password for now".

## Decision

- **The online version runs as `staging`.** The whole site needs a password, and verified schemes show as a preview. The server's setup script already does this, so no code changes.
- **Only people the owner gives the password to can open it.** They're told to use made-up answers.
- **Nothing is published,** and no student is invited to use it for themselves.
- **v1.0 ends with that version online,** by the same date (14 February 2027). Opening to students comes after v1.0, when the owner decides.
- **Everything built for students stays:** the privacy step, consent, the notice and its marked gap, and the daily check of official pages.

## Alternatives considered

1. **Open to students, with the owner's name in the privacy notice only.** The clearest way to meet the law, and still open for later. Not what the owner wants now.
2. **Open to students without a name.** Rejected. We found nothing official that says a project name is enough.
3. **A company, so that its name is on the site.** Not for now. It costs money every year, for a site that earns none.
4. **No online version, only pictures and a local demo.** Rejected. Putting it online is part of what the project should show.

## Consequences

**Positive**
- The owner's name isn't needed on the site.
- Most of the launch checklist stops being urgent. What's left is technical.

**Negative**
- No student is helped yet, and nobody outside can judge how useful it is.
- An interviewer needs a password, which is one more step. The README's pictures show the site without it.
- Nothing stops a visitor from typing their own details. The same protections apply, because the site is the same: answers aren't stored or logged. If it happens often, or the password spreads, this has to be looked at again.

**To open to students later:** finish `docs/launch-checklist.md`, starting with row 1, then change `staging` to `production` with the owner's go-ahead (ADR 0006).
