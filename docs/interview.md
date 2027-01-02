# Interview questions, with short answers

Each answer says what was decided, why, and where to look. Say it in your own words, and open the file if they want more.

## GrantEd in 30 seconds

Students in Ireland can get grants, tax credits and hardship funds, but the rules are spread over dozens of official sites. GrantEd asks a few questions, then shows which schemes may fit, why, and the official words behind each rule. It has 132 schemes on record in the Republic and Northern Ireland, and shows one only after every official page behind it has been read twice. Python, FastAPI, PostgreSQL and React, as one app.

## A 5-minute demo

Start it before the call (`docker compose up --build`, then http://localhost:8080) and do one full run, so nothing is slow. If it won't start, use the pictures in the README.

| Minute | Show | Say |
| --- | --- | --- |
| 0 | The home page | The problem: the money is there, but the rules are on dozens of sites |
| 1 | "Find my support". Trinity, undergraduate, full-time, law | "Still possible" falls with each answer. The engine picks each question, so nobody writes "if they rent, ask about the landlord" |
| 2 | Choose "Not sure" once, then "See results so far" | Not sure is UNKNOWN, never a yes. That's three-valued logic |
| 3 | Open the Law Students' fund, then one requirement | Every line has its official quote and source. No AI decides anything |
| 4 | `research/schemes/sch-roi-rtc/2026.yaml`, then a test in `test_example_students.py` | A rule is data, and made-up students prove it |
| 5 | Reload the page: the answers are back. Then close the tab | They live in the tab only. The server never stores them |

It says "Preview", because no scheme is published yet. Say so: publishing is a decision a person makes.

**To send someone the online version,** give them the address, the user name and the password, with this:

> This is a private demo of my project. Please use made-up answers, not your own details. It isn't open to students yet.

The same password also opens the admin page, where nothing can be changed. Set a new one when you've finished applying somewhere.

**Why is it locked?** The software is ready before the duties are. Real students' answers would make me responsible for personal data about income and disability. Before that, I'd finish the launch checklist. → `docs/decisions/0014-portfolio-piece-first.md`

## The engine

**How does it decide?** Each scheme's rules are a tree of conditions, stored as data. A plain Python function walks the tree and gives TRUE, FALSE or UNKNOWN, with a reason for every condition. The same answers always give the same result. → `docs/eligibility-engine.md`

**Why not let an AI decide?** A wrong answer could cost someone money, and an AI can't show that it applied the rule. Here, each result can be traced to an official quote and tested.

**What happens when a student skips a question?** The answer is UNKNOWN, never a yes or a no. With two values we'd have to guess. With three, "one failed condition settles it" and "we need one more answer" both come from the logic itself. → `backend/app/eligibility/truth.py`

**How does it choose the next question?** It judges the rules with the answers so far and asks only what could still change a result. Someone who doesn't rent never hears about landlords, and no code says so.

**How do you know the rules are right?** Three ways. Every fact has a quote from an official page, read twice, at least a day apart. Every rule has made-up students whose results were worked out from those quotes. Then a test gets each requirement slightly wrong, over 500 ways, and fails if no student notices. Writing those students found three rules that offered an exception to people it couldn't help. → `backend/tests/unit/eligibility/test_example_students.py`

## Choices and what they cost

| Question | Answer | The cost |
| --- | --- | --- |
| Why FastAPI? | Pydantic checks every request, and the API's description comes from the same types, so the website's types can be generated | Smaller toolbox than Django: no admin or accounts out of the box |
| Why PostgreSQL? | The rules between facts are enforced by the database: no overlapping amounts, no fact without a source. Rule trees fit in JSONB | One more thing to run. For this few schemes a file could do, but wouldn't refuse bad data |
| Why one app, not microservices? | One person and one release. Modules have borders, and a test fails if code crosses them | Can't scale or release one part alone. Nothing needs that |
| Why is the data in Git, not only in a database? | Every change is reviewed, dated and can be undone. The database is a copy that can be rebuilt in seconds | A change needs a pull request, so it isn't instant |
| Why no Redis or queue? | The only background job is a daily check, and GitHub runs it | If students ever wait on slow work, this changes (ADR 0003) |
| Why no accounts? | They cost about two weeks and mean storing sensitive answers, and the idea works without them (ADR 0001) | Nobody can save their results |

## Privacy and security

**How is personal data protected?** It isn't kept. Answers live in one request and in the student's own browser tab, until it closes. Disability needs explicit consent and is never saved. The API reads the database in read-only transactions, no query contains an answer, and logs hold only the handler, status and time. Tests check it, and CI searches the running containers' logs for a marked answer. → `docs/security-and-privacy.md`

**Is that enough for GDPR?** No. Using an answer for a second still counts, and disability is sensitive. An assessment against the law lists what must change before launch. → `docs/compliance.md`

## Keeping it true

**What if an official page changes?** A script reads the pages every day. It checks that each quote is still there, and lists what changed in one GitHub issue. It never edits a record: a person or Claude reads the page first.

**What did AI do here?** Claude wrote most of the code, and researched and checked the schemes. I set the scope, made the decisions in the ADRs, and am the only one who can publish. The site tells students that an AI does the checking. *(Say this first, before they ask.)*

## Good stories

- **The slow request.** Asking for the next question took 130 ms, because every rule was judged again after each answer. Now only the rules that read that answer are judged: 40 ms. A test compares the fast way with the obvious way, and another counts the work, not the seconds.
- **The site that locked itself up.** With many requests at once, every worker thread waited for a database connection, and the requests holding the connections waited for a thread. Nobody got an answer for 30 seconds. I expected slowness and only found this by testing the whole chain with a second visitor. Now each request gives its connection back before it needs another thread.
- **The honest "no".** Four rules gave a firm no that the official pages didn't support. They now say "ask the provider".
- **The clean check that wasn't.** An automated accessibility check found nothing. A real screen reader then found that a mistake on a form was never read out.
- **The rule nobody could follow.** We'd written that a mistake in a published record is corrected in a new file, and a check made sure of it. Following one record from start to finish showed that the new file wasn't allowed either. Each half was tested, and the whole wasn't.
- **The check that could be fooled.** The guard on published records searched for text, so writing `"published"` in quotes got past it. Now it reads the file properly.
- **The limit that wore off.** The containers that see answers may not write their memory to disk, and a test proved it. On the real server the limit was gone: Docker hadn't told systemd about it, so it vanished when Ubuntu reloaded after an update. I found it only because a script checks the promise on the real machine. Now the test reloads systemd first.
- **The timetable that wasn't.** GitHub was asked to check our sources at 04:41 and did it after noon, every day. With the same delay, the weekly security build would have missed the server's visit and arrived a week late. Looking at when jobs really ran, and not at their settings, showed it.

## How would it scale?

One small server is enough for a long time. The rules stay in memory, because they change only when a release does, and the API keeps nothing about a student between requests. So the next step is more copies of it. The real limit is research: each new scheme needs reading and checking every year.

## What I'd do differently

Starting points. Use your own.

- Write the example students before the rules, not after.
- Try the real questionnaire earlier: tidy test data hid mistakes that real answers showed.
- Put it in front of a real student in week 2, not at the end.
- Settle the hosting and its cost in week 1, because it holds up the last steps.
