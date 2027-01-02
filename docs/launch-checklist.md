# Launch checklist: Republic of Ireland

**For later.** GrantEd is a portfolio piece behind a password for now ([ADR 0014](decisions/0014-portfolio-piece-first.md)), so this list waits until the owner wants to open it to students. The locked version needs only rows 4 and 5 from the first table, and the technical checks marked "on the real server".

**As of 1 Jan 2027. GrantEd isn't ready to open.** The locked version is online, and nothing is published. This is a list of gaps, written by an AI assistant (Claude). It isn't legal advice, and ticking every box wouldn't prove that GrantEd is compliant.

**How to read it.** *Law* means that a text requires it, on our reading. *Regulator* is official guidance. *Good practice* is neither. Sources are in `compliance.md`, and the evidence for the technical rows is in `security-and-privacy.md`.

- ✅ Done and tested
- 🟡 Partly done, or done and not yet tried on a real server
- 🔴 Missing
- **Blocks** means: don't open until it's done

## What needs the owner, in order

| # | What | Why | Blocks |
| --- | --- | --- | --- |
| 1 | **How a student finds out who's responsible.** The owner doesn't want their name on the site. The options are under finding 2 in `compliance.md`. No home address without advice (finding 17) | Law: GDPR Article 13(1)(a) | Yes |
| 2 | **The mailbox:** done, on free Gmail. The owner turned on two-step sign-in and set the sender's name to "GrantEd Support" (31 Dec) | Good practice, Article 32 | Should |
| 3 | **Read the privacy notice and the impact assessment,** and accept or change them. That includes keeping the disability question with consent, and 12 months for messages | Law: Articles 5(2) and 35 | Yes |
| 4 | **The AWS account and domain name:** done (1 Jan) | Nothing can be checked for real without it | Yes |
| 5 | **One GitHub setting:** Settings, Branches, "Do not allow bypassing the above settings". It was still off today | Good practice, Article 32 | Should |
| 6 | **Decide on qualified advice.** The six questions are at the end of `compliance.md` | We can't settle them | Owner's call |
| 7 | **Five students try it,** with made-up answers. Also a real phone, and NVDA on Windows. Everything to say and look for is in `student-test.md` | Regulator, and it finds real problems | Should |
| 8 | **The go-ahead to publish and open** | Only the owner can give it (ADR 0006) | Yes |

## Privacy and legal

| | What | Basis | Where it stands | Left to do |
| --- | --- | --- | --- | --- |
| 🟡 | Privacy notice | Law: Articles 12 to 14 | On the site, linked from the footer and the privacy step | Rows 1 to 3, and what AWS records. **Blocks** |
| ✅ | A privacy step before the questions | Law: Article 13 (when data is collected) | Tested. Not used as consent | |
| 🟡 | A lawful basis for each use | Law: Article 6 | Chosen, with a balancing test | Owner accepts. **Blocks** |
| ✅ | Consent for health data | Law: Article 9(2)(a), and 16 as the age in the Data Protection Act 2018, s.31 | A separate tick, enforced by the API. Tested | Advice on the wording is worth having |
| 🟡 | Impact assessment | Law: Article 35, on the DPC's rule of thumb | Draft | Owner accepts. **Blocks** |
| ✅ | Cookies and browser storage | Law: S.I. 336 of 2011, reg. 5 | No cookies or trackers. Answers are in the tab only, until it closes | |
| ✅ | Analytics | | None, so no consent is needed | Adding any needs a new look first |
| 🟡 | Requests from people about their data | Law: Articles 12 and 15 to 22 | Procedure drafted, and the address is on the site | Owner accepts the procedure. **Blocks** |
| 🟡 | How long things are kept, and deletion | Law: Article 5(1)(e) | Answers done and tested | Owner confirms messages |
| 🟡 | Breach plan | Law: Articles 33 and 34 | Drafted | Owner reads it |
| 🟡 | Record of processing | Law: Article 30 | Drafted | The owner keeps a copy with their own name on it, outside this public repository |
| 🔴 | Contract with AWS | Law: Article 28 | The account exists (1 Jan). Its terms haven't been saved | Save a copy of them. **Blocks** |
| 🔴 | Contract with the mail provider | Law: Article 28, if it acts for us | Gmail. Google says that it doesn't act for us on a free account, so there's no contract to sign. The notice says that it uses its own policy | Advice is worth having |
| ✅ | Privacy by design | Law: Article 25 | Nothing stored on the server, income as a range, questions asked only if they matter | |
| 🟡 | Users under 18 | Regulator: DPC Fundamentals | Same protection for all, and a part of the notice for them | Ask a tester who's new to college |
| ✅ | Data protection officer | Law: Article 37 | Not required, in our reading | Look again if GrantEd grows |
| ✅ | Saying that an AI wrote the pages | Law, if it applies: AI Act Article 50(4) | On every scheme's page | |
| ✅ | Licences of what we use | Law | `/licences.md` | |
| 🟡 | Claims about wrong guidance | Needs advice | Careful words, sources, "not a decision" | Row 6 |

## Security

| | What | Where it stands | Left to do |
| --- | --- | --- | --- |
| ✅ | Accounts and sessions | None exist. Answers are tied to the student's own browser, with no id to guess | |
| ✅ | The admin page | Locked, with the owner's password. A stranger is refused on the real server (1 Jan) | |
| 🟡 | Database | Holds no student data. The API can only read. No open port. Nightly backup and a tested restore, both tried on the real server (2 Jan) | See that the nightly ones arrive in S3 |
| ✅ | HTTPS | Works on the real domain, with a Let's Encrypt certificate, and `http://` is sent to it (2 Jan) | |
| 🟡 | Encryption of the disk and backups | In the AWS script | Check on the real account |
| ✅ | API: input checks, size limit, request limits | Tested | See that limits count each visitor on the real server |
| ✅ | Secrets | None in Git. Production refuses the example password | |
| ✅ | Logs without personal data | Tested on containers and on the real server, with marked answers (2 Jan) | |
| 🟡 | Answers never written to disk | The limit didn't hold on the real server (2 Jan). Fixed, and tested on containers | See it there (`check_server.sh`). **Blocks** |
| 🟡 | Knowing when the site is down | GitHub looks, and opens an issue. Tried with a dead address (1 Jan). GitHub can be hours late | A check that runs on time, such as a small one on AWS outside the server |
| ✅ | Package checks and updates | Weekly, with fixed versions | |
| ✅ | Common web attacks: injection, scripts, framing | Tested. Two reviews on record | A last look at the live site, Day 28 |
| 🟡 | Two-step sign-in on GitHub, AWS, the domain and the mailbox | On for the mailbox, the owner says. Claude can't see any of them | Owner, for the other three |

## Product and running it

| | What | Where it stands | Left to do |
| --- | --- | --- | --- |
| ✅ | Accuracy | 121 schemes for the Republic, each read twice against official pages by an AI assistant | No person has checked them. A sample by the owner would help |
| ✅ | Sources and "last checked" dates | On every scheme | |
| ✅ | Noticing when an official page changes | Every day, with a GitHub issue. 28 of the first 122 pages refused automatic visits | Fresh copies of four pages in launch week |
| ✅ | Reporting a mistake | An address on every scheme's page and in How it works. Tested | Someone has to read the mailbox |
| 🟡 | Accessibility | Automated checks on every page, keyboard, one screen reader | A real phone and NVDA |
| ✅ | Errors and lost connections | Clear messages. Nothing typed is lost. Tested | |
| 🟡 | Three browser engines | Tested on every change to the website | iPhone |
| 🟡 | Deployment | Online on AWS, behind a password (1 Jan) | Days 27 and 28: the limits, a look at the bill, and the tests against the live site. **Blocks** |
| 🟡 | Someone to look after it | Owner and Claude | Agree how often to read the issues and the mailbox |

## The last day before opening

1. Every row marked **Blocks** is done.
2. A marked, made-up answer goes through the live site, and is in no log, table or disk file.
3. The notice, the impact assessment and this list are read once more against the live site.
4. The owner says to publish, in chat.
