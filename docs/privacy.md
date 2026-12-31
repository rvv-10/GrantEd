# Privacy

Written on 29 Dec 2026 for the guest-only, stateless v1.0 (ADR 0001). **The notice is a draft and isn't published.** It isn't legal advice. The evidence behind each claim is in `security-and-privacy.md`.

## What happens to an answer

1. The student picks an answer. It's kept in the memory of that browser tab.
2. After each answer, the website sends the answers so far to GrantEd's API, over HTTPS once it's live. The API works out the next question or the results, and replies.
3. The API forgets them. They aren't written to a database, a file or a log.
4. Reloading or closing the tab clears the tab's copy.

GrantEd sends no answer to anyone else, and no AI model sees one.

## Questions that need extra care

| Question | Why GrantEd asks |
| --- | --- |
| Do you have a disability or condition that affects your study? | Two funds are only for disabled students. It never asks which condition |
| Do you identify as female? | One UCD scholarship is only for women |
| Citizenship and UK immigration status | Most grants and loans depend on them |
| Household income, as a band | Grants have income limits |
| Long-term welfare payments, housing support | They open or rule out some schemes |

Every one can be skipped, with "Not sure" or "Prefer not to say". Skipping never counts as a yes or a no: the scheme then says what it still needs to know.

## Draft notice for students

> **Your privacy**
>
> **We don't keep your answers.** GrantEd uses them to pick your next question and work out your results. Then they're gone. There's no account, and we can't look up what you told us.
>
> **You can skip any question.** Some ask about disability, income or citizenship, because some funds depend on them. We never ask for your name, PPS or National Insurance number, bank details, documents or a diagnosis.
>
> **On a shared computer,** close the tab when you finish. That clears your answers.
>
> **No cookies, adverts or trackers.** *[Hosting: say here what the host records about a visit, such as an IP address, and for how long.]*
>
> **We don't decide.** GrantEd gives guidance from official pages. Only the provider can say whether you qualify. No AI model sees your answers.
>
> **Questions or a complaint?** Contact *[name and address, from the owner]*. You can also complain to the Data Protection Commission in Ireland, or the Information Commissioner's Office in the UK.

## The risks, briefly

| Risk to a student | How likely | What we do |
| --- | --- | --- |
| Someone sees their answers on a shared screen or computer | Possible | Nothing is stored. The notice says to close the tab |
| Answers leak from the server | Unlikely | Nothing is stored or logged, and tests check it |
| A wrong result makes them miss money, or waste time | Possible | "Unknown" is never a yes or a no, every rule links to its official page, and providers decide |
| They feel pushed to reveal a disability | Possible | One question, no details, easy to skip, and the reason is given |

## Questions for someone qualified

The owner needs answers to these before launch. `privacy-brief.md` explains each one, with the official guidance and our own view, ready to send. A university law clinic or a college's data protection office may help. The Data Protection Commission also takes [questions from organisations](https://www.dataprotection.ie/en/contact/how-contact-us).

1. What's the lawful basis for using the answers? Does the disability question need separate, explicit consent before it's sent?
2. Is a full Data Protection Impact Assessment required, or is the table above enough?
3. GrantEd is run from the Republic and also serves Northern Ireland. Does it need a representative in the UK?
4. Some students are 16 or 17. Does the UK's Children's Code apply, and what would change?
5. Who is the data controller: the owner in person?
