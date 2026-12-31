# Privacy brief, for someone qualified to check

Written on 31 Dec 2026 by an AI assistant from official guidance. **It isn't legal advice, and the views below haven't been checked by a lawyer.** Each question needs a yes, a no or a correction.

## What GrantEd is

A free website, not launched yet, that helps students in the Republic of Ireland and Northern Ireland find funding. One student in the Republic runs it, as a personal project. It earns nothing and has no staff.

- A student answers questions and sees which schemes may fit, with links to the official pages. There's no account, and it never asks for a name.
- The answers go to our server over HTTPS after each question. The server works out the reply and forgets them. They're never written to a database, file or log. Reloading or closing the tab clears the browser's copy.
- The rules are fixed and checked in advance. No AI sees an answer. GrantEd gives guidance, and only the provider of a scheme decides.
- Any question can be skipped.
- The server will be in AWS's Dublin region. Like any website, it handles visitors' IP addresses to reply and to limit abuse. Our own logs don't keep them.

**The questions that need care:**

| Question | Why it's asked |
| --- | --- |
| "Do you have a disability, long-term health condition, mental-health condition or learning difficulty that affects your studies? You can skip this" | Some funds are only for disabled students. It never asks which condition |
| "Do you identify as female? You can skip this" | A few awards are only for women |
| Citizenship and UK immigration status, household income, welfare payments, housing support | Most schemes depend on them |

## The five questions

### 1. What's the lawful basis, and does the disability question need separate consent?

- **Guidance:** health data is a special category, and using it is [prohibited except in limited circumstances](https://www.dataprotection.ie/en/organisations/know-your-obligations/lawful-processing/special-category-data) set out in Article 9 of the GDPR.
- **Our view:** legitimate interests for the ordinary questions. For the disability question, explicit consent (Article 9(2)(a)): a short statement and a button beside that question, before anything is sent.
- **Please check:** is that right? Is it enough for that one question, or should it cover the others in the table too?
- **Another way:** ask "Would you like to see funds for disabled students?" instead. That asks what someone wants to see, not about their health. Would it still count as health data?

### 2. Is a Data Protection Impact Assessment (DPIA) required?

- **Guidance:** the DPC says a DPIA is [mandatory where a high risk is likely](https://www.dataprotection.ie/en/organisations/know-your-obligations/data-protection-impact-assessments), and good practice when it isn't clear. Processing that meets two or more of its criteria will need one. Sensitive data, vulnerable people and evaluating someone's situation are among them.
- **Our view:** do one, without settling whether it's strictly required. The [DPC's sample template](https://www.dataprotection.ie/sites/default/files/uploads/2024-11/Sample-DPIA-Template-EN.pdf) will be used.
- **Please check:** is a short DPIA enough for a site this size?

### 3. Does GrantEd need a representative in the UK?

- **Guidance:** [Article 27 of the UK GDPR](https://www.legislation.gov.uk/eur/2016/679/article/27) asks for one when a controller outside the UK offers services to people there. The exception is processing that is occasional, unlikely to be a risk, and doesn't use special category data on a large scale.
- **Our view:** unclear. The scale is small and nothing is kept, but a public website may not count as "occasional". The ICO's own pages word the exception differently from each other.
- **Please check:** does the exception cover GrantEd? If not, what's the smallest proper arrangement?

### 4. What changes for students aged 16 and 17?

- **Guidance, Republic:** a child is [anyone under 18](https://www.irishstatutebook.ie/eli/2018/act/7/enacted/en/print) (Data Protection Act 2018, section 29). The DPC's [Fundamentals](https://www.dataprotection.ie/sites/default/files/uploads/2021-12/Fundamentals%20for%20a%20Child-Oriented%20Approach%20to%20Data%20Processing_FINAL_EN.pdf) cover services that are likely to be used by children.
- **Guidance, UK:** an older ICO page on [who the Children's Code covers](https://cy.ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/childrens-information/childrens-code-guidance-and-resources/age-appropriate-design-a-code-of-practice-for-online-services/services-covered-by-this-code/) says it doesn't apply to a service established only in the EEA. That may have changed since the UK left the EU.
- **Our view:** treat every student as if they could be under 18. That mostly happens already: no accounts, tracking, adverts or profiles, private by default, and plain words.
- **Please check:** does the Children's Code apply? Is anything missing, and can a 16-year-old give the consent in question 1?

### 5. Who is the data controller?

- **Our view:** the person who runs GrantEd, in their own name, because they decide what's asked and why. AWS would be a processor.
- **Please check:** is that right, and which contact details must the notice show?

## Also useful

The [draft privacy notice and the list of risks](privacy.md), and the [evidence behind each claim](security-and-privacy.md). Corrections to the notice's wording are very welcome.

## How this was checked

The DPC's pages and the Data Protection Act were read directly on 31 Dec 2026. The ICO's website refuses automatic visits, so its pages, and Article 27, were read only as search results.
