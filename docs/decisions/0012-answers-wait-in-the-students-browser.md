# ADR 0012: Answers wait in the student's own browser

- **Status:** Accepted
- **Date:** 2026-12-31
- **Supersedes:** the parts of ADR 0001 that say the browser holds answers in memory only, and that refreshing loses them. The rest of ADR 0001 stands: no accounts, and nothing on the server
- **Revisit when:** students ask to continue on another device, or accounts are planned

## Context

The owner found that answers weren't being stored, and asked for a fix that keeps only what's needed, without accounts.

It wasn't a fault. ADR 0001 decided to store nothing: no table holds an answer, the API can't write to the database, and the website kept answers in the memory of one tab. But a real problem came with it. A reload, or a phone that drops a page it isn't showing, lost up to 40 answers, and nobody could stop and finish later.

ADR 0001 left room for this: "If added later, make it opt-in and easy to clear."

## Decision

1. **The server still keeps nothing.**
2. **The tab keeps a copy by itself** (`sessionStorage`). Reloading loses nothing, and closing the tab clears it. It starts only after the student presses the button on the privacy step.
3. **The device keeps one only if the student asks** (`localStorage`), after being told what it means. It lasts 30 days after their last change. A browser can't delete it by itself on the day, so it's deleted the next time GrantEd is opened there.
4. **They can delete it** on the results, on the privacy notice and where they check their answers.
5. **The answer about disability is never written to either.** It's asked again after a reload. The API refuses it unless the student agreed to its use (GDPR Article 9(2)(a)).
6. **Results aren't kept.** They're worked out again, so they always follow the newest rules.
7. **If a question has changed since, the API refuses the old answers,** and the student is told and asked again. Guessing could give a wrong result.

Each answer belongs to the browser it was typed in. There's no id, account or link, so there's nothing that could be mixed up or looked up by someone else on the internet.

## Alternatives considered

1. **Store answers on the server for an anonymous session.** Rejected. It would build a database of incomes that has to be protected, expired, backed up and reported if it leaks, and it needs an identifier in the browser anyway. It gives a student nothing extra on the same device.
2. **Accounts.** Rejected, as in ADR 0001. They'd also need a name or an email address.
3. **A link or code to continue elsewhere.** Rejected for now. Whoever has the link has the answers.
4. **Keep on the device by default.** Rejected. Students use library computers. The law on storing things on someone's device (S.I. 336 of 2011, regulation 5) also asks for consent unless it's strictly necessary, and keeping answers for a month isn't.
5. **Encrypt the copy in the browser.** Rejected. The key would be in the same browser, so it would only look safer.

## Consequences

**Positive**
- A reload loses nothing, and students can come back.
- The server has no more to protect than before.

**Negative**
- Anyone who uses the same browser profile can read saved answers. The student is told this before they choose.
- No continuing on another device, and clearing the browser's data deletes the answers.
- Some browsers bring back a tab's copy when a closed tab is reopened. The privacy notice says so.
- After a reload, results are marked "so far" until the question about disability is answered or skipped again.
