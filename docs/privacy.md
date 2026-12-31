# Privacy

**The notice for students is the page itself:** `frontend/src/pages/PrivacyPage.tsx`, at `/privacy`. This file only says how it fits together, so that there aren't two copies. None of it is legal advice.

| Document | What it's for |
| --- | --- |
| The page at `/privacy` | What students are told (GDPR Articles 12 to 14). Written, and it still has marked gaps |
| [impact-assessment.md](impact-assessment.md) | The risks to students, and what lowers them |
| [privacy-procedures.md](privacy-procedures.md) | The record of processing, how long things are kept, requests, and a breach |
| [compliance.md](compliance.md) | The law behind it all, with sources |
| [launch-checklist.md](launch-checklist.md) | What's still missing before launch |
| [security-and-privacy.md](security-and-privacy.md) | The evidence for each claim |

## What happens to an answer

1. The student reads "Before you start" and presses the button.
2. They pick an answer. It's in the page's memory, and a copy goes in that tab's storage.
3. The answers so far go to GrantEd's API, over HTTPS once it's live. It works out the next question or the results, replies, and forgets them.
4. Closing the tab clears the copy. If the student chose "Save for later", their browser keeps it for 30 days after the last change (ADR 0012).

**Disability is different.** It needs a separate tick, the API refuses it without one, and no browser storage ever holds it.

GrantEd sends no answer to anyone else, and no AI model sees one.

## When the notice has to change

If a question, a host, an outside service or the storage changes: change the page, `NOTICE_DATE` in `frontend/src/notice.ts`, and the impact assessment, in the same pull request. Every student then sees the privacy step again.
