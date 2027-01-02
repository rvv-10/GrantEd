# Security and privacy checklist

Reviewed on 29 Dec 2026 (Day 34), and the code again on 31 Dec, on a local copy with made-up answers. "Tested" names the test that would fail if it stopped being true. "Checked" means looked at once, by hand. Nothing is deployed, so nothing here is about a live site, and this isn't legal advice.

GrantEd has no accounts, sessions, payments or uploads. Its one password opens the read-only admin page. What's left to protect is the answers a student gives, the research, and whether the site stays up.

## Answers aren't kept

| Claim | How we know |
| --- | --- |
| No answer reaches a log or a database query | Tested (`test_evaluate_endpoint.py`, `test_questions_endpoint.py`). Checked: marked answers sent to both endpoints, correct and broken, with PostgreSQL logging every statement. None was in either log or in the database's files |
| The API can't write to the database | Tested twice over: its transactions are read-only, and in the containers its own PostgreSQL user may only read (`test_make_reader.py`, and CI tries a delete from inside the API's container) |
| A refused request never repeats the answer | Tested. The reply can repeat the *name* of an unknown question, because that's what was wrong |
| No answer stays in the server's memory | Tested (`test_memory_and_crowds.py`): what's kept is the same whoever asked |
| No cookies, and no answer in the address | Tested (`assessment.test.tsx`, and end to end) |
| The browser keeps answers only until the tab closes (ADR 0013) | Tested (`keeping.test.tsx`, and end to end): a reload, a new tab, deleting, blocked storage and damaged data |
| A whole questionnaire leaves the database exactly as it was | Tested in CI: a copy of the database before and after every end-to-end test is the same, byte for byte |
| The browser sends answers only to GrantEd's own two addresses, and nothing to any other site | Tested end to end: every request during a whole questionnaire is checked |
| The answer about disability needs explicit consent, and is never saved in the browser | Tested: the API refuses it without consent, and the browser's storage is searched for it |
| No IP address in a log | Tested on the running containers, after every end-to-end test. The API logs the handler, status and time only |
| Skipping is always possible, and sensitive questions offer "Prefer not to say" | Tested end to end |

While a request is answered, the answers are in the server's memory. That's still using personal data, even for a few milliseconds. **So answers are sent to the server, and never stored there.**

**Found and fixed on 31 Dec:** the planned server has a swap file, so Linux could have written part of that memory to its disk. The two containers that see answers may no longer use it, and crash dumps are off. **It wasn't enough on the real server** (2 Jan): `check_server.sh` found both containers allowed to use swap again. Docker's limit is lost when Ubuntu reloads systemd, which it does after an update. Now systemd itself forbids it, and CI reloads systemd before it looks. Still to be seen on the real server.

## Attacks

| Risk | What stops it | How we know |
| --- | --- | --- |
| SQL injection | SQLAlchemy builds every query. No query contains an answer | Tested, with hostile ids and values |
| Script injection | React escapes text. The browser may run only GrantEd's own scripts (Content Security Policy) | The policy is tested on the containers |
| A research link that runs code | Every link must start with `https://` | Tested. **Found and fixed in this review:** nothing checked it before, though every link was fine |
| Running code through a rule | Rules are data. Operators come from a fixed list, with no `eval` | Tested |
| Overload | 64 KB limit on a request, 20 errors at most in a reply, and limits for one address on questions and results, on the API and on everything (counted in memory, never logged). The research is kept in memory, so a request reads almost nothing | Tested: the limits on the containers, that a second request reads nothing again, and that 120 visitors at once don't lock it up. **Found and fixed on 31 Dec:** one visitor could stop the site for everyone |
| Someone runs up the bill | The limit on everything, and an email when far too much is sent | The limit is tested. The email isn't, until there's a server |
| Unapproved schemes shown by mistake | Production refuses to start with the preview on. A public address must be production, or `staging`, where the whole site needs a password | Tested, also on the containers |
| A stranger opens the admin page | Caddy asks for a password, and nobody has one until it's set. The page can only be read, and what it shows is public on GitHub anyway | Tested on the containers, with the address written six ways. Guessing is limited to 100 tries in 10 seconds, so the password has to be long: 14 characters at least |
| A published record changed quietly | CI compares each one with `main` | Tested |
| A hostile official page | The source checker never changes a record, never repeats a page's words, and skips a site that asks it to wait too long | Tested |

## What GrantEd is built from

- Every Python and npm package has a fixed version and a fingerprint. A weekly check looks for known holes: none on 29 Dec.
- GitHub Actions are pinned to exact commits, get read-only access by default, and don't leave the token on disk.
- GitHub looks for leaked keys, refuses a push that holds one, and has a private way to report a security hole (turned on by the owner, 31 Dec).
- No password, key or `.env` file was ever committed (checked: the whole history, with patterns for common keys).
- PostgreSQL, Python and Caddy get their security fixes every week, even when nothing in GrantEd changes. A version that doesn't start is undone.
- The containers run with a read-only disk and almost no privileges. The database has no open port.

## Still to do before launch

| What | Who | When |
| --- | --- | --- |
| See that the request limit counts each visitor separately on the real server | Claude | Day 27 |
| Check what the host itself logs, such as IP addresses, and put it in the privacy notice | Claude | With the hosting |
| Try the checks above again on the live site | Claude | Day 28 |
| Fill the gaps in the privacy notice | Owner: how to find out who's responsible, how long messages are kept, and approval | Before launch |
| Stop administrators skipping the required checks | Owner, in GitHub's settings | Now |
| Everything else, legal and practical | See `launch-checklist.md` | Before launch |
