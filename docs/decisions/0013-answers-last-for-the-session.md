# ADR 0013: Answers last for the session only

- **Status:** Accepted
- **Date:** 2026-12-31
- **Supersedes:** point 3 of ADR 0012, "Save for later" (30 days on the device), and what it says about it elsewhere
- **Revisit when:** the owner decides whether matching should move into the browser (see below)

## Context

ADR 0012 let a student keep their answers on their device for 30 days if they asked. The owner decided the same day: "Answers are held only in the user's browser session", and "Answers are cleared when the session ends".

## Decision

- **The tab's `sessionStorage` is the only copy.** Reloading or going to another page loses nothing. Closing the tab clears it, and a new tab starts from the beginning.
- **"Save for later" is gone,** with everything behind it. Nothing is written to `localStorage` or a cookie.
- **"Delete my answers" stays,** for someone on a shared computer who can't be sure the tab will be closed.
- The rest of ADR 0012 stands: nothing is kept on the server, the answer about disability is never written anywhere, and results are worked out again after a reload.

There was no server storage to remove. No table, file, log or analytics tool has ever held an answer.

## What this doesn't change

**Answers are still sent to GrantEd's API,** over HTTPS once it's live, because that's where the rules are judged. It uses them for a few thousandths of a second and forgets them. So "never stored on the server" is true and tested, and "never sent to the server" isn't true. Making it true means judging the rules in the browser, which is a different decision about the architecture (ADR 0001). It's with the owner.

## Alternatives considered

1. **Keep the 30-day option.** Rejected by the owner.
2. **Memory only, with no `sessionStorage`.** Rejected. A reload would lose up to 40 answers again.
3. **Clear the answers after a time without use.** Not done. It could delete them while a student looks for a payslip, and nobody has asked for it.

## Consequences

- Less to explain, and less left behind on a shared computer.
- Nobody can stop and finish tomorrow, unless they leave the tab open.
- Some browsers bring back a tab's copy when a closed tab is reopened. A website can't prevent that. The privacy notice says so, and suggests deleting first.
