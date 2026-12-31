# Security and privacy checklist

Reviewed on 29 Dec 2026 (Day 34), and the code again on 31 Dec, on a local copy with made-up answers. "Tested" names the test that would fail if it stopped being true. "Checked" means looked at once, by hand. Nothing is deployed, so nothing here is about a live site, and this isn't legal advice.

GrantEd has no accounts, sessions, payments or uploads. Its one password opens the read-only admin page. What's left to protect is the answers a student gives, the research, and whether the site stays up.

## Answers aren't kept

| Claim | How we know |
| --- | --- |
| No answer reaches a log or a database query | Tested (`test_evaluate_endpoint.py`, `test_questions_endpoint.py`). Checked: marked answers sent to both endpoints, correct and broken, with PostgreSQL logging every statement. None was in either log or in the database's files |
| The API can't write to the database while answering | Tested: its transactions are read-only |
| A refused request never repeats the answer | Tested. The reply can repeat the *name* of an unknown question, because that's what was wrong |
| No answer stays in the server's memory | Tested (`test_memory_and_crowds.py`): what's kept is the same whoever asked |
| Nothing in cookies, browser storage or the address | Tested (`assessment.test.tsx`, and end to end) |
| No IP address in a log | Tested on the running containers, after every end-to-end test. The API logs the handler, status and time only |
| Skipping is always possible, and sensitive questions offer "Prefer not to say" | Tested end to end |

While a request is answered, the answers are in the server's memory. That's still using personal data, even for a few milliseconds.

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
- No password, key or `.env` file was ever committed (checked: the whole history, with patterns for common keys).
- PostgreSQL on the server moves to the newest version 16 every week. Python and Caddy get their fixes when the images are built, which is at every merge into `main`.
- The containers run with a read-only disk and almost no privileges. The database has no open port.

## Still to do before launch

| What | Who | When |
| --- | --- | --- |
| Build the images again every week, so Python and Caddy get security fixes when nothing merges | Claude | With the hosting |
| See that the request limit counts each visitor separately on the real server | Claude | Day 27 |
| See that the browser rule "always use HTTPS" (HSTS) is really sent. Caddy adds it over HTTPS, checked by hand on a local copy | Claude | With the domain name |
| Give the API its own database user that can only read. Today it's the owner of the tables, held back by read-only transactions | Claude | With the hosting, which may remove the live database |
| Check what the host itself logs, such as IP addresses, and put it in the privacy notice | Claude | With the hosting |
| Try the checks above again on the live site | Claude | Day 28 |
| Publish the privacy notice (draft in `privacy.md`) | Owner: a contact address and approval | Before launch |
| Make `frontend` and `e2e` required checks, and stop administrators skipping them | Owner, in GitHub's settings | Now |
| Turn on Dependabot alerts, secret scanning, push protection and private vulnerability reporting | Owner, in GitHub's settings | Now |
| The legal questions in `privacy.md` | Owner, with someone qualified | Before launch |
