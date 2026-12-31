# Data protection impact assessment

**Draft of 31 Dec 2026, for the launch in the Republic of Ireland. Nobody has approved it, and no lawyer or data protection professional has read it.** An AI assistant (Claude) wrote it from the code, following [GDPR Article 35(7)](https://eur-lex.europa.eu/eli/reg/2016/679/oj) and the [Data Protection Commission's sample template](https://www.dataprotection.ie/sites/default/files/uploads/2024-11/Sample-DPIA-Template-EN.pdf). The owner is responsible for GrantEd, so only they can accept it. It isn't legal advice.

Nothing is deployed. What it says about the server is the plan, and is checked again when a server exists.

## 1. Is an assessment required?

**We treat it as required.** The law asks for one when a high risk is likely (Article 35(1)). The DPC lists factors to look at, and [says](https://www.dataprotection.ie/en/organisations/know-your-obligations/data-protection-impact-assessments) as a rule of thumb that processing which meets at least two "will require a DPIA". GrantEd appears to meet three:

| Factor | GrantEd |
| --- | --- |
| Evaluation or scoring, including profiling of someone's economic situation | Yes. Rules sort people by income and circumstances |
| Sensitive or very personal data. The DPC's list names financial data | Yes. Income, welfare payments and, with consent, disability |
| People who may be vulnerable | Yes. Some users will be under 18, and some short of money |
| Automated decisions with legal or similar effects | Not in our reading: only the student sees the result, and the provider decides |
| Large scale, combined data sets, monitoring, new technology | No. Ordinary web software, no other data source, and no tracking. The number of users isn't known yet |

**What isn't certain:** whether GrantEd is really "likely" to cause a high risk, when it stores nothing. We didn't use that doubt as a reason to skip this.

## 2. What GrantEd does, and why

Students miss money because they don't know it exists. GrantEd asks questions, compares the answers with each scheme's published rules, and shows what might fit, with the reason and the official page. It's free, earns nothing, and isn't connected to any provider.

It covers support for students in the Republic. It isn't aimed at Northern Ireland or Great Britain (ADR 0011).

### Whose data, and what

| Data | Whose | Kind |
| --- | --- | --- |
| Course, college, level, qualifications | The student | Ordinary |
| Where they live and have lived, citizenship, age | The student | Ordinary, and private to many |
| Whether they identify as female | The student | Not on the law's special list, but treated as delicate |
| Household income as a range, long-term welfare payment, dependent children, other students in the house | The student, parents, partner, children | **Financial and family** |
| Rent, landlord, State housing support, tax and fees | The student and parents | **Financial** |
| Disability or health condition: yes or no, never which | The student | **Health data, Article 9** |
| IP address | Every visitor | Ordinary. Personal data, as on any website |
| Messages sent to the contact address | Whoever writes | Whatever they write |

There are about 40 possible questions, and nobody sees them all, because only one that could change a result is asked. Seven that are private to many people also offer "Prefer not to say". GrantEd never asks for a name, PPS number, bank details, documents or a diagnosis.

### Where it goes

```mermaid
flowchart LR
    subgraph device["The student's device"]
        page["Page, in memory<br/>all answers, results"]
        tab[("This tab's storage<br/>answers, not disability")]
        saved[("Browser's storage, 30 days<br/>only if they ask<br/>answers, not disability")]
        page --> tab
        page -.->|"Save for later"| saved
    end
    subgraph server["Planned server: AWS, Dublin"]
        caddy["Caddy<br/>counts requests by IP address,<br/>in memory"] --> api["API<br/>works out the reply,<br/>then forgets"]
        db[("Database<br/>schemes and rules only")] --> api
    end
    page <-->|"HTTPS"| caddy
```

| Step | What happens | Who can see it | How it ends |
| --- | --- | --- | --- |
| Before | A privacy step says what's asked, why, and where it goes. The student presses a button to go on | | |
| Collect | The student picks an answer, or skips. Disability needs a separate tick first | The student | |
| Use | The answers so far are sent to the server after each question, and again for results. Fixed rules work out the reply. No AI model is involved | Nobody in normal use. Someone who controlled the server could read them as they pass | The server forgets them once it replies |
| Keep, in the tab | A copy lets a reload lose nothing | Anyone at that device while the tab is open | When the tab closes, or "Delete my answers" |
| Keep, on the device | Only after "Save for later" and a warning | Anyone who uses that browser | 30 days after the last change, at the next visit. Or "Stop saving" or "Delete" |
| Share | Nothing is shared with a college, SUSI or anyone else | | |

**There's no user account,** and no number or code that links answers to a person. So one student can't open another's answers through the site.

## 3. Who was asked

- **Students:** not yet. Article 35(9) says to ask them "where appropriate". Five testers are planned, with made-up answers. Ask which questions felt too private, and what they thought happened to their answers
- **A data protection officer:** none. GrantEd doesn't appear to need one (Article 37(1)): it isn't a public body, and it does no large-scale monitoring or large-scale use of health data
- **A lawyer or specialist:** none. The owner decided not to for now

## 4. Necessity and proportion

| Processing | Purpose | Lawful basis | Is it needed? Is there a gentler way? |
| --- | --- | --- | --- |
| Ordinary answers | Find schemes that could fit | Legitimate interests, Article 6(1)(f) | The rules can't be judged without them. Questions that can't matter aren't asked, income is a range, and every one can be skipped |
| Disability | Find support for disabled students | Explicit consent, Articles 6(1)(a) and 9(2)(a) | Four of the 121 schemes for the Republic depend on it. The gentler way is not to ask, and to show those four to everyone. The owner asked to keep the questionnaire, so it needs consent of its own |
| Copy in the tab | Not losing answers on a reload | Legitimate interests. Under the ePrivacy rules, strictly necessary for what the user asked for ([S.I. 336 of 2011](https://www.irishstatutebook.ie/eli/2011/si/336/made/en/print), regulation 5(5)). Our reading | Ends with the tab, and holds no health answer |
| Copy on the device | Coming back later | Consent, for both laws (regulation 5(3)) | Off until asked for. 30 days is our choice: long enough for one application, and easy to change |
| IP address | Replying, and stopping one visitor from overloading the site | Legitimate interests | Counted in memory for 5 or 10 seconds, never logged |
| Messages | Answering, and fixing mistakes | Legitimate interests. A legal duty for rights requests, Article 6(1)(c) | A mailbox used only for GrantEd |

**The privacy step isn't consent.** It gives information (Article 13). Pressing its button is never treated as the basis for anything.

### The balancing test for legitimate interests

The three parts are the ones in the [DPC's guidance](https://www.dataprotection.ie/sites/default/files/uploads/2020-04/Guidance%20on%20Legal%20Bases.pdf).

1. **The interest.** Students find support they can ask for. It's their interest as well as ours.
2. **The need.** Shown above. The weak point is whether a *server* is needed, and that's below.
3. **The balance.** Students type the answers to get exactly this result, so nothing is a surprise. Nothing is kept by us, shared or used again. Against that: the answers are private, some users are under 18, and some answers are about people who don't know.

**Our view:** the interest wins, as long as the server stores nothing and the notice is complete. A qualified person should confirm it.

### Why not work it out on the student's device?

That would be more private, because no answer would leave it. Two things speak against it for now. The rules would need a second engine in another language, and if the two ever disagreed, a student would get a wrong answer about money. And someone who broke into the site could still read answers, by changing the page.

**Proposed:** keep the server for v1.0, because a wrong result is the more likely harm. Look again before accounts, or if anything shows that answers aren't being forgotten.

### Rights

| Right | How it works here |
| --- | --- |
| To be told (Articles 13 and 14) | The privacy step, a line beside the disability question, and the notice. It's public, so that a parent or partner can read it too |
| Access, correction, deletion | Students see, change and delete their answers themselves. We hold none, so there's nothing for us to look up (Article 11). Messages are handled as in `privacy-procedures.md` |
| Restriction, portability | The same. They'd apply to messages |
| To object | Stop and delete. The notice says so under its own heading (Article 21(4)) |
| To take back consent | Choose "Prefer not to say", "Stop saving" or "Delete". As easy as giving it (Article 7(3)) |
| Not to be subject to an automated decision (Article 22) | In our reading, no such decision is made. This changes if a college ever uses GrantEd's results |

## 5. Risks

Likelihood is remote, possible or probable. Harm is minimal, significant or severe. "After" is what's left **once the to-dos are done**.

| # | Risk, and what it could do to someone | Likelihood | Harm | Before | What lowers it | After |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | **Someone breaks into the server or the code, and reads answers as they pass.** Shame, pressure in the family, or a scam aimed at someone short of money | Remote | Severe | Medium | Nothing stored to steal. Only the site's own scripts may run. Fixed package versions and a weekly check for holes. Read-only containers. No open port but the website. A breach plan. **To do:** checks that bind administrators too, and two-step sign-in on every account | Low |
| 2 | **Answers end up on a disk or in a log** | Remote | Significant | Medium | Tests send marked answers and look for them. No swap or crash dumps for the containers. **To do:** repeat it on the real server | Low |
| 3 | **Someone else sees answers left in a browser,** such as in a library or a shared house | Possible | Significant | Medium | Gone with the tab by default. Longer only after a clear warning. Never the health answer. Delete buttons | Low to medium |
| 4 | **A wrong "no"** makes a student miss money they need | Possible | Significant | Medium | "Not sure" is never a no. Every reason links to an official page. Near an income limit, it says to ask. Official pages are checked every day. **To do:** a way to report a mistake | Low to medium |
| 5 | **A wrong "looks like a fit"** wastes time, or someone counts on money that doesn't come | Possible | Significant | Medium | "Looks like a fit", never "you qualify". The privacy step and every page say that the provider decides | Low to medium |
| 6 | **Someone feels pushed to reveal a disability,** or doesn't see what they agree to | Possible | Significant | Medium | A separate tick, off by default, that says why. Skipping is always there. The server refuses the answer without consent | Low |
| 7 | **Income and circumstances are used against someone,** such as by a lender, a landlord or a college | Remote | Severe | Medium | We hold nothing to hand over or sell, and share nothing. A new use would need a new assessment first | Low |
| 8 | **A student under 18 doesn't understand** what happens | Possible | Minimal | Low | Plain words, no adverts, nudges or profiles kept. The consent line says 16 or older. **To do:** ask a tester who's new to college | Low |
| 9 | **A parent or partner doesn't know** they're being described | Probable | Minimal | Low | Never a name. Ranges and counts. Forgotten at once. A public notice | Low |
| 10 | **AWS or its parent company could be reached from outside the EEA,** or keeps records of visits | Possible | Minimal | Low | Server in Dublin. Contract terms with standard clauses. No traffic logs turned on. **To do:** read the real terms and settings | Low |
| 11 | **Messages pile up in a mailbox,** or it's broken into | Possible | Significant | Medium | **To do:** a mailbox of its own, two-step sign-in, a deletion date, and a provider chosen with its contract in mind | Low |

**The accuracy risks (4 and 5) can't be removed.** An AI assistant wrote and checked the records, so it could have misread a rule the same way twice. The site says so.

**Children.** We don't ask anyone's age to let them in, because that would mean collecting more. Everyone gets the same high protection.

## 6. Does the DPC have to be consulted?

**Not in our view.** Article 36 asks for it when a high risk remains that can't be lowered. We rate none as high after the measures above, and the highest are "low to medium". This is our own judgement. If the owner, a tester or a specialist rates one as high, consult the DPC **before** launch. It then has up to eight weeks to answer, and can extend that.

## 7. Outstanding actions

| Action | For risk | Who | When |
| --- | --- | --- | --- |
| Name the controller and a contact address in the notice | 6, 8, 9 | Owner | Before launch |
| Choose the mail provider and how long messages are kept | 11 | Owner | Before launch |
| Stop administrators skipping GitHub's checks | 1 | Owner | Now |
| Two-step sign-in on GitHub, AWS, the domain and the mailbox | 1, 11 | Owner | As each is opened |
| "Report a mistake" on every scheme's page | 4, 5 | Claude, once there's an address | Before launch |
| Check the real server: logs, swap, HTTPS, limits | 1, 2, 10 | Claude | Day 28 |
| Save AWS's data processing terms, and note its records of visits | 10 | Owner opens the account, Claude reads | Day 23 |
| Test with five students, and add what they say to part 3 | 4, 5, 8 | Owner | Before launch |
| Read this and accept it, or not | All | Owner | Before launch |

## 8. Sign-off

| Item | Name and date | Notes |
| --- | --- | --- |
| Measures approved by | *Not yet* | |
| Remaining risks accepted by | *Not yet* | Risks 3, 4 and 5 can be lowered but not removed |
| Data protection officer's advice | None | GrantEd has none |
| Specialist's advice | None | Recommended for the points in `compliance.md` |
| Review again | *Not yet* | Before launch, then once a year, and whenever a question, a host or an outside service changes |
