# Privacy procedures

**Draft of 31 Dec 2026, for the owner to accept.** For the launch in the Republic. Short, so that they can be followed on a bad day. The law behind them is in `compliance.md`.

## Record of processing

GDPR Article 30 asks for this. Update it when something changes.

| | Answers | Disability | Visits | Messages |
| --- | --- | --- | --- | --- |
| **Controller** | *Owner's name and contact address* | Same | Same | Same |
| **Purpose** | Choose the next question, and show schemes that may fit | Find support for disabled students | Send the site and stop abuse | Reply, fix mistakes, handle rights |
| **Whose data** | Students and their households | Students | Visitors | People who write to us |
| **What data** | Course, home, age, citizenship, family, income range, welfare, housing, tax, fees, gender | Yes or no | IP address | Email address and what they write |
| **Lawful basis** | Article 6(1)(f) | Articles 6(1)(a) and 9(2)(a) | Article 6(1)(f) | Article 6(1)(f), or 6(1)(c) for rights |
| **Who receives it** | AWS, as our processor | Same | Same | *The mail provider* |
| **Outside the EEA** | Not planned. AWS's terms cover any access from elsewhere | Same | Same | *Depends on the mail provider* |
| **Deleted by us** | When the request is answered | Same | After 5 or 10 seconds. *AWS's own records: to check* | *Suggested: 12 months after the last reply* |
| **On the student's device** | With the tab, or 30 days if they ask | Never saved | Nothing | Nothing |
| **Protection** | HTTPS, nothing stored or logged, read-only containers, no use of the disk | Same, and refused without consent | Never logged by us | *A mailbox with two-step sign-in* |

**Showing that consent was given** (Article 7(1)): we keep no record of who agreed, because that would mean storing health data about them. Instead, the API accepts the answer only together with the agreement, the wording is in Git with its history, and tests check both.

## How long things are kept

| What | How long | Status |
| --- | --- | --- |
| Answers on the server | Not kept | Implemented and tested |
| Answers in the tab | Until it closes | Implemented and tested |
| Answers saved on the device | 30 days after the last change | Implemented and tested. The number is ours, and can change |
| Request counts by IP address | 10 seconds at most | Implemented and tested |
| Server logs: what was called, when, and whether it worked. No visitor data | The newest 30 MB for each container | Implemented, not on a real server yet |
| Backups | They hold research only, never student data | Implemented |
| Messages | *Suggested: 12 months after the last reply* | **Owner to confirm** |
| Records of requests, complaints and breaches | *Suggested: 3 years, without names where possible* | **Owner to confirm** |

The law asks for a limit we can justify, and gives no number (Article 5(1)(e)).

## If someone writes to us

**Any request or complaint about personal data gets a reply.** Write down the date it arrived.

| By when | What |
| --- | --- |
| Within a few days | Say that we have it |
| Within one month (Article 12(3)) | Answer it. If it's complicated, say why it will take longer, up to two months more, before the first month is up |

- **"What do you have about me?"** We keep no answers and can't look anyone up. What we do have is this conversation. Offer a copy, or to delete it.
- **"Delete my data."** Delete the messages and confirm it. For the answers, explain "Delete my answers" on the privacy notice: only their own browser has them.
- **"I object."** Tell them to stop and delete, as above. For messages, stop using them unless there's a strong reason.
- **Don't ask for identity documents.** There's nothing to match them with. If someone sends documents or medical details, delete them and say so.
- **Always say** that they can also complain to the [Data Protection Commission](https://www.dataprotection.ie/en/contact/how-contact-us).

**A mistake about a scheme** isn't a privacy matter, but it can cost someone money. Check the official page the same day if possible, correct the record, and thank the person.

## If answers may have been exposed

We store none, so the likely case is that someone changed the site or got into the server, and could read answers **as they passed**.

**The clock:** 72 hours from when we're reasonably sure that it happened (Article 33(1)).

1. **Stop it.** Take the site down. Stop the server, but don't delete it, because it holds the evidence.
2. **Write down** what was seen, when, and by whom. Keep adding to it.
3. **Work out** when it started and ended, which pages were affected, which answers could be read, and about how many people. We may not know the number. Say so.
4. **Decide, and write down why:**

| If | Then |
| --- | --- |
| A risk to people is unlikely | Tell nobody, but keep the record |
| There may be a risk | Tell the DPC within 72 hours, through its [website](https://www.dataprotection.ie/en/organisations/know-your-obligations/breach-notification). Don't wait for all the facts: more can follow |
| The risk is high, for example income or disability with an IP address | Tell the people as well (Article 34). We have no addresses, so put a clear notice on the first page, with the dates, what could be read and what to do |

5. **If the page's own code was changed,** answers saved in browsers could have been read too. Say so in the notice, and how to delete them.
6. **Fix the cause** before the site returns, and change every password and key.
7. **Record every breach,** even one that nobody had to be told about (Article 33(5)).

Only the owner sends anything to a regulator. Claude can prepare it.

**How would we notice?** GitHub warns about leaked keys and vulnerable packages. AWS's alarms email the owner about unusual traffic. The daily and weekly checks fail loudly. Someone quietly reading traffic could still be missed, so the main protection is keeping them out.

## Once a year, and before launch

- Read this, the impact assessment and the privacy notice again. Are they still true?
- Send a marked, made-up answer through the live site, then look for it in the logs
- Delete old messages
- Check whether the law or the guidance changed
