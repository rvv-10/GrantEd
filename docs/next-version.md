# After v1.0: weak spots, next steps and lessons

Written on 1 January 2027, for the end of v1.0 (Day 42). The order is Claude's suggestion. What gets built is the owner's decision.

## Weak spots, honestly

| What | Why it matters | What would fix it |
| --- | --- | --- |
| **No real student has used it** | Everything was tested with made-up students, and we know what they should find. A real one may misread a question | Five people, with `docs/student-test.md` |
| **No person has checked the records** | An AI assistant read every page twice, and can misread a page the same way twice | The owner reads a sample: ten records beside their official pages |
| **The records are for one year** | Most are for 2026/27. New rules come out each spring and summer, for over a hundred schemes | A yearly round. It's the biggest cost of keeping GrantEd going |
| **28 of the first 122 official pages refuse automatic visits** | A change there isn't noticed by itself | Fresh copies, saved by hand |
| **GitHub starts timed jobs late** | The daily page check started between 7½ and 8½ hours late, three days in a row. The uptime check has the same problem, so a broken site may go unnoticed for hours | Good enough behind a password. Before opening: a small check on AWS, outside the server, that runs on time |
| **One small server** | If it stops, the site is away until it's back. Nothing is lost, because the database is rebuilt from Git | Good enough for now. A second one costs at least as much again |
| **AWS's free plan ends on 1 July 2027** | The site stops, unless the account is upgraded before then | The owner chooses: pay, move to something cheaper, or stop |
| **Three things about phones and screen readers** | Never tried: a real iPhone, TalkBack or VoiceOver, and NVDA. One test in Safari's engine failed once, on the consent box, and we never found out why | An hour with each |

Smaller ones are in `docs/progress.md`, under "Technical debt".

## What to build next

**The most valuable next step isn't a feature.** It's watching five students use it. Every idea below is a guess until then.

| | What | Why | What it costs |
| --- | --- | --- | --- |
| 1 | SUSI's part-time grant (`SCH-ROI-SUSI-PT`) | It's national, and made for part-time students | One record, and perhaps one new question |
| 2 | More colleges in the Republic | Five are covered in detail. Students anywhere else see only the national schemes | About a day for each college, then a check every year |
| 3 | Opening to students | It's the point of GrantEd | No code to speak of. The duties in `docs/launch-checklist.md` come first (ADR 0014) |
| 4 | Deadline reminders | Missing a date is how students lose money they could have had | The first thing that needs an email address, so stored personal data, accounts (ADR 0001) and a job queue (ADR 0003) |
| 5 | Northern Ireland | It's built and tested, and switched off | Someone in the UK to represent GrantEd, first (ADR 0011) |

**Not next:** an AI that answers questions, a payment of any kind, and a phone app. The website already works on a phone, and an answer that can't be traced to a rule is what GrantEd exists to avoid.

## Lessons

- **Write the expected answer before the code.** Working out by hand what made-up students should get found three wrong rules. The tests we had were all green.
- **A page that hasn't changed can still prove you wrong.** Reading the same page a second time found gaps in our records far more often than changes on the page.
- **"Tested" says nothing about the joins.** The rule for correcting a published record passed its own tests, and couldn't be followed from start to finish.
- **Make a check fail before trusting it.** One of ours would have missed an answer in a log, because of how `grep --quiet` ends a pipe.
- **A timetable is a promise by somebody else.** "Every day at 04:41" meant after noon. Look at when a job ran, and not at when it was asked to.
- **The cheap decisions were the ones about leaving things out.** No accounts, no queue and no stored answers saved weeks, and removed most of the privacy risk.
- **Settle money and accounts first.** The server's files were ready days before there was an account to put them on.
