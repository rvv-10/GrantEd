# Legal and privacy assessment

Written on 31 Dec 2026 by an AI assistant (Claude), from legislation, regulators' guidance and GrantEd's own code. **It isn't legal advice, no lawyer has checked it, and it doesn't say that GrantEd is compliant.** It says what the texts appear to require, what GrantEd does today, and what to change. No regulator, lawyer or organisation was contacted.

GrantEd isn't online yet, so every statement about it comes from the code and from tests on a local copy.

## The answer, briefly

**GrantEd isn't ready to open yet, but most of the reasons are now fixed.** On 31 Dec the owner decided to open **only in the Republic of Ireland** (ADR 0011), so the law that counts is the GDPR and Irish law. The UK points (findings 4 to 6) are kept below for a later launch in Northern Ireland.

| Problem found | Now |
| --- | --- |
| The disability question had no lawful condition (finding 1) | It asks for explicit consent, and the API refuses the answer without it. Tested |
| No privacy notice, and nobody named (finding 2) | The notice is written and on the site. The contact address is there. **How a student finds out who's responsible is still open** (finding 2) |
| No impact assessment (finding 3) | Written, in draft. **The owner has to read and accept it** |
| "Never stored" wasn't proven for the planned server (finding 7) | Fixed in the server's files. **Still to be checked on a real server** |

`launch-checklist.md` has everything that's left, in order.

**Later the same day, the owner put off opening to students** (ADR 0014). Until then the online version is a locked demo, tried with made-up answers. This assessment is about the open version.

## How to read this

| Label | Meaning |
| --- | --- |
| **Law** | The text of a law requires it, on the facts we have |
| **Law, if** | It's required only if a stated condition is true, and the condition isn't settled |
| **Regulator** | A regulator recommends it. Not binding, but the usual measure of what's reasonable |
| **Good practice** | Nobody requires it. It lowers a real risk |

"Must" is used only for **Law**. Where a conclusion is our own reading, it says so. Numbers such as [G9] point to [Sources](#sources).

## What GrantEd does with personal data

| Data | Where it goes | How long | Evidence |
| --- | --- | --- | --- |
| Answers: income band, citizenship, age, welfare, housing, course, college, disability, gender | Browser tab → Caddy → API → reply. Sent after every question, and again with the results | While each request is answered. On the student's own device: in the tab until it's closed (ADR 0013). Never disability | `frontend/src/features/assessment/`, `keeping.test.tsx`, `test_evaluate_endpoint.py`, `test_questions_endpoint.py` |
| Answers about other people: household income and welfare, parents' tax and fees, number of dependants, whether the landlord is a relative | Same | Same | `backend/app/profile/fields.py` |
| IP address | Caddy, to reply and to count requests | In memory, for windows of 5 or 10 seconds. No access log, and it's removed from error logs | `infrastructure/caddy/Caddyfile` |
| Emails to the contact address | Google, because the mailbox is on Gmail | Not decided | `frontend/src/notice.ts` |

No name, email, PPS number, bank detail or document is asked for. No answer goes to an AI model, an analytics service or any other company, except the company that runs the server.

**Is it personal data?** Treat it as yes. The answers arrive with an IP address, and the EU's Court of Justice has held that a dynamic IP address is personal data for a website that has the legal means to identify the visitor [C1]. A full set of answers may also point to one person by itself: a small college course, an age, a nationality and an income band. Not storing them lowers the risk. It doesn't take GrantEd outside the law, because "processing" covers any use, including collection [G4].

**Which laws apply?**

- **GDPR and Ireland's Data Protection Act 2018:** yes. GrantEd is run from the Republic [G3(1)]. The exception for "purely personal or household activity" [G2(2)(c)] is hard to claim for a public site that processes strangers' answers (our reading).
- **UK GDPR and the UK's Data Protection Act 2018:** not aimed at any more. This was written when GrantEd still covered Northern Ireland, and it's why findings 4 to 6 exist. **When it covered both, the answer was yes, in our reading.** A site that merely can be opened from the UK isn't enough. One that shows it means to serve people there is [UK3(2)(a), G recital 23]. GrantEd names Northern Ireland, asks for income in pounds and lists Student Finance NI. Being free makes no difference. **Since 31 Dec,** none of that is on the site: no Northern Irish scheme or college, no pounds, and How it works says that Northern Ireland isn't covered. Someone there can still open the site, so a qualified person should confirm that this is enough.

## Findings, most serious first

The findings describe GrantEd as it was on the morning of 31 Dec. "Now" and "Fixed" say what has changed since.

### High: settle before any real student uses it

#### 1. The disability question has no lawful condition

- **Law.** Health data may not be processed unless an exception applies [G9(1), G9(2)]. The UK rule is the same. A lawful basis for ordinary data is needed as well [G6(1)].
- **What GrantEd does.** It asks "Do you have a disability, long-term health condition, mental-health condition or learning difficulty that affects your studies?" The answer goes to the server at once. The question can be skipped, but nothing asks for consent. Skippable isn't the same as explicit consent.
- **How broad this is.** The Court of Justice reads the special categories widely. Data that lets someone deduce a person's health is enough, even when it's only probable [C2, paras 83 and 90]. A direct question is well inside that.
- **What depends on it.** 5 of the 132 schemes.

| Option | What it does | Cost |
| --- | --- | --- |
| **A. Stop asking (recommended)** | Show those schemes to everyone they could otherwise fit, marked "for disabled students". No health data is collected. This is data minimisation [G5(1)(c)] | Non-disabled students see up to a few extra cards |
| B. Ask for explicit consent | A short statement with Yes and No beside the question, before anything is sent. The EDPB gives almost exactly this as an example [E1, example 17]. Consent must be informed, provable, and as easy to withdraw as to give [G7] | More to build and explain. GrantEd would have to show that consent was given while keeping no records. A child under 16 can't give it alone in Ireland (finding 8) |
| C. Ask "Would you like to see funds for disabled students?" | Softer | It may still reveal health, given how widely the court reads it. It isn't a safe way out |

**Now: option B,** because the owner asked to keep the questionnaire and to ask for separate consent where it's needed. A box that starts empty says "I'm 16 or older, and I agree to GrantEd using my answer to find disability support for me". The answer can't be sent without it, skipping needs none, and "Prefer not to say" takes it back. We keep no list of who agreed, because that would be a record of health data. Instead, the design shows it: the API refuses an answer that comes without the agreement, and the wording's history is in Git. Whether that's enough to "demonstrate" consent [G7(1)] is for a qualified person. Option A is still the safer one.

**The other delicate questions.** None of these is on the special-category list by itself, so they need care, not explicit consent:

- **"Do you identify as female?"** (17 of 133 yearly records). Gender isn't on the list. For some people the answer could reveal more, which is a small risk that remains. Keep it optional and say why it's asked.
- **Citizenship and immigration status.** Nationality isn't listed, and "racial or ethnic origin" is. We read these as ordinary but sensitive.
- **Long-term welfare payment.** It covers the whole household and names no payment, so it says little about anyone's health.
- **Income.** Ordinary personal data in law, and private to most people. Asking for a band is the right design.

GrantEd rightly doesn't ask about ethnicity, religion or refugee status, although some funds depend on them. Those stay as "check with the provider".

#### 2. No privacy notice, and nobody named

- **Law.** When data is collected, people must be told, in clear and plain language: who is responsible and how to reach them, each purpose and its lawful basis, the legitimate interest relied on, who receives the data, transfers abroad, how long it's kept, their rights, how to complain, and whether they have to answer [G12, G13].
- **What GrantEd does.** One line under the questions, a "Prefer not to say" button, and a draft in `privacy.md`. The site has no privacy page.
- **What the draft still lacks:** the owner's name and contact, and what the host records (both left blank), the lawful bases, the legitimate interest, AWS as a recipient, transfers, most of the rights, and the notice about other people's data (finding 9).
- **To do.** Publish a privacy page, linked from the footer and from the question page. The controller is the owner in person, because they decide what is asked and why [G4(7)]. **Owner:** a name and a contact address.
- **The owner's name (31 Dec).** The owner doesn't want it on the site. We found no rule that accepts only a project name and an email address, and none that names the exact words a person must use:
  - The GDPR and the DPC's list both ask for the controller's "identity **and** contact details" [G13], so an address alone covers half. EU regulators' guidance says that it should allow "easy identification of the controller" (read as a search result).
  - **Offering the name to anyone who asks** is better than silence. It's still not what the text says, so the risk would be the owner's to accept.
  - **Registering GrantEd as a business name** gives away more. The owner's name and "usual residence" go on a file that "any person may" inspect ([Registration of Business Names Act 1963](https://www.irishstatutebook.ie/eli/1963/act/30/enacted/en/print.html), ss. 4(1)(e) and 16(1)).
  - **A company** would be the controller, and its name would be the one on the site. It has costs and yearly filings, and its directors' names are public, as far as we know. We didn't look into it further. Writing "© GrantEd" doesn't make one.
  - **The name in the privacy notice only,** and nowhere else, is the option that clearly meets the text.
- **Now:** written and implemented at `/privacy`, and linked from the footer and from a privacy step before the first question. Gaps are marked, and a test stops anything from being published while they're there.

#### 3. No impact assessment

- **Law, if** a high risk is likely [G35(1)]. The Irish regulator (DPC) lists cases where one is mandatory once a first screening shows that. One is using "profiling or algorithmic means or special category data as an element to determine access to services" [D1]. GrantEd guides and doesn't decide access, so it may fall outside that. But the DPC also says, as a rule of thumb, that processing which meets two of its factors "will require a DPIA" [D1]. GrantEd appears to meet three: evaluating people's economic situation, financial and health data, and users who may be vulnerable. **So we treat it as required.**
- **To do.** Write one before launch with the DPC's template [D2]. It must cover the processing, its necessity, the risks and the measures [G35(7)], and one uncomfortable question: **could the rules run in the browser, so that no answer is ever sent?** They could. We chose the server so that there's one tested engine and no second copy of the rules. The assessment has to defend that choice or change it.
- If a high risk remains that can't be reduced, the regulator must be consulted before starting [G36(1)]. We don't expect that.
- **Now:** written, in `impact-assessment.md`. It's a draft until the owner accepts it.

#### 4. A representative in the UK is probably required (only for a launch in Northern Ireland)

- **Law, if** the exception doesn't apply. A controller outside the UK that serves people there must appoint a representative in the UK, in writing [UK27(1)]. The exception needs all three: occasional processing, no special category data on a large scale, and a risk being unlikely [UK27(2)(a)].
- **Our reading.** GrantEd fails the first. The EDPB says processing is occasional only if it isn't regular and falls outside the normal activity [E2], and the ICO refers to the same test [I1]. Matching students is GrantEd's whole activity. Dropping the disability question helps with the other two parts and not with this one.
- **To do.** Settle this before opening to Northern Ireland. The representative may be a person or an organisation [E2], so one trusted adult living in the UK who agrees in writing may be enough. We didn't find a UK source that confirms this for an unpaid friend or relative. They would be a contact for students and the regulator, and the owner stays liable. **This is the clearest case for qualified advice.**

### Medium: before launch

#### 5. The UK data protection fee (only for a launch in Northern Ireland)

- **Law, if** UK GDPR applies. Controllers pay a yearly charge, unless everything they do is exempt [U1 reg. 2]. The smallest tier is £52 [U1 reg. 3]. None of the listed exemptions clearly fits a public eligibility tool. The non-profit one covers only members and people in regular contact.
- **Regulator.** The ICO says that controllers abroad must pay if UK GDPR covers them, and that it decides case by case whether to pursue one [I2].
- **To do.** The owner decides on the £52 together with finding 4. It costs money, so Claude won't do it.

#### 6. Complaints and rights

- **Law, if** UK GDPR applies. Since 19 June 2026, a controller must make it easy to complain to it directly, for example with a form that can be completed online, acknowledge a complaint within 30 days, and reply without undue delay [U2 s.164A].
- **Law.** Requests about someone's data must be answered within a month [G12(3)]. GrantEd can't find anyone's answers, because none exist. The law allows for that: it need not collect more just to identify someone, but it should say so [G11].
- **To do.** Give one contact route on the privacy page, say plainly that there's nothing to look up, and write a half-page procedure.
- **Now:** the procedure is in `privacy-procedures.md`, and the notice says it. The contact route waits for the owner's address. The UK's 30 days don't apply to a launch in the Republic.

#### 7. "Your answers are never stored" could be untrue on the server

- **Law.** What people are told must be accurate [G5(1)(a)], and security must fit the risk [G32].
- **What we found.** `infrastructure/scripts/setup.sh` gives the server a 1 GB swap file. When memory runs short, Linux may write part of the API's or Caddy's memory to it, and an answer could be in there. A crash report could do the same. This was read in the code, not observed. The planned disk is encrypted, so the risk is small, but the promise is absolute.
- **Fixed the same day** in the server's files: the two containers that see answers may not use swap, and crash dumps are off. CI checks both on running containers. On the real server, crash dumps are off, but the swap limit had been lost (2 Jan). It's now set in systemd too. **Still to do:** see that on the real server.

#### 8. Students under 18

- **Law.** A child is anyone under 18 in Irish data protection law [IE s.29], and some first-years and most sixth-years are. If GrantEd relies on **consent**, a child under 16 in Ireland, or under 13 in the UK, needs a parent's [IE s.31, UK8]. With legitimate interests, children's interests weigh more [G6(1)(f)].
- **Law, if** UK GDPR applies: services that children are likely to use must take into account how best to protect and support them [UK25(1A)].
- **Regulator.** The DPC's Fundamentals apply where a significant number of children really use a service, even if it wasn't made for them. They ask for a high level of protection for everyone unless ages are checked [D3]. The ICO's Children's Code has 15 standards. An older ICO page says it doesn't cover a service established only in the EEA [I3], and we couldn't confirm that this still holds.
- **What GrantEd does.** Much of what they ask: no accounts, tracking, adverts, nudges or profiles, and plain words. Don't add an age gate, because it would mean collecting more.
- **Now:** the notice has a part for under-18s, the consent line says 16 or older, and the impact assessment covers children.
- **No issue now:** the Irish offence of profiling children (s.30) has never been commenced, and it covers only companies [IE s.30].

#### 9. Questions about other people

- **Law.** Parents, partners and housemates have rights too, and must normally be told [G14]. An exception covers disproportionate effort, if the information is made public instead [G14(5)(b)].
- **What GrantEd does.** At least seven questions concern other people, as a band, an amount, a count or a short choice. None asks for a name.
- **Now:** the notice has a part about other people in the household. It's public, so they can read it too.

#### 10. The paperwork behind the promises

| What | Status | GrantEd today | To do |
| --- | --- | --- | --- |
| Reason for a lawful basis | **Law** [G5(2), G6(1)(f)] | Drafted in `impact-assessment.md` | The owner accepts it. A contract basis fits badly: there are no terms, and nobody signs up |
| Record of processing | **Law** [G30] | Drafted in `privacy-procedures.md` | The exception for small organisations is lost when processing isn't occasional [G30(5)]. One page is enough |
| Contract with AWS | **Law** [G28(3)] | No account yet | AWS says its data processing terms, with UK terms, apply automatically through its Service Terms [A1]. Save a copy when the account opens |
| Breach plan | **Law** [G33] | Drafted in `privacy-procedures.md` | Tell the DPC within 72 hours unless a risk is unlikely. Tell students if the risk is high [G34]. Record every breach, reported or not [G33(5)] |

With nothing stored, the realistic breach isn't a stolen database. It's **someone changing the website's code or getting into the server and reading answers as they arrive**. The plan should start there: take the site down, find out how long it lasted, and tell people through the site, because we can't email anyone.

#### 11. Saying that an AI wrote the summaries

- **Law, if** the duty covers GrantEd. Since 2 August 2026, anyone who publishes AI-generated text to inform the public on matters of public interest must say so. The exception needs human review and a person with editorial responsibility [AI Art. 50(4)]. The July 2026 changes to the AI Act left this part alone [AO].
- **Our reading.** Guidance on public student funding could well be "public interest". The Act leaves out people using AI for purely personal, non-professional activity [AI Art. 2(10)], and it isn't clear that a public site qualifies. GrantEd can't count on the human-review exception, because Claude writes and verifies the records (ADR 0010).
- **What GrantEd does.** It said that an AI assistant **checked** each scheme, and not that one **wrote** it.
- **Fixed the same day:** both are said now, on every scheme's page and on How it works.

#### 12. Accessibility

- **Law, if** GrantEd is a "service" under them, which looks likely. Ireland's Equal Status Act covers services open to the public, and expects reasonable accommodation at no more than nominal cost [IE2 s.4]. Northern Ireland's Disability Discrimination Act names access to information services, paid or not [U3 s.19]. How far that reaches a provider in Dublin isn't clear.
- **Not required:** the European Accessibility Act covers listed services such as e-commerce, which GrantEd isn't, and leaves out very small businesses that provide services [IE3 reg. 5(4)]. The web accessibility rules are for public bodies [IE4].
- **What GrantEd does.** Automated checks on every page, a full run by keyboard, and one real screen reader.
- **To do.** The planned tests with NVDA and a real phone, and a line saying how to report a problem or ask for help another way.

#### 13. Wrong guidance

- **Law, if** the owner acts as a "trader", meaning for their trade, business or profession [IE5 s.2]. Then misleading statements are prohibited in both places [IE5 s.42, U4]. An unpaid student project looks outside that, but a portfolio has a professional purpose, so this isn't certain.
- **Needs advice.** Whether someone who misses money because of a wrong result could claim for careless advice. We didn't research that case law.
- **What GrantEd does.** Reasons and sources for every result, "Looks like a fit" and not "You qualify", and "Guidance, not a decision" on every page.
- **To do.** A short "What GrantEd is and isn't" section, with a way to report a mistake and a promise to correct it. Don't write "we accept no liability" and rely on it: whether such a line works needs advice.

#### 14. Testing with real students

- **Law.** The planned test with five students is processing too, and so are notes about them.
- **To do.** Test with made-up students. Keep no recording, no names, and only notes on the site itself.

### Low: tidy up

| # | Finding | Status | To do |
| --- | --- | --- | --- |
| 15 | The built website contains React and other MIT packages, and the Geologica font (SIL Open Font License), without their licence texts. The built files have none | **Law** (licence terms) | Fixed the same day: every build publishes `/licences.md` |
| 16 | The site reproduces about 1,870 short quotes. Irish law allows quotations with acknowledgement if they don't harm the owner [IE6 s.52(4)]. Repeatedly taking small parts of a database can add up to a substantial part [IE6 s.324(3)] | **Law, if** | Keep quotes short, always beside the page's title and link, as now. Never copy a whole page. UK law wasn't checked |
| 17 | Ireland's electronic commerce rules make online service providers show a name, email and **geographic address** [IE7 reg. 7]. They cover services "normally provided for remuneration" | **Law, if** | A free, advert-free site has a good argument that they don't apply. The privacy law's name and contact are needed anyway. Ask before publishing a home address |
| 18 | Some listed schemes are loans. A credit intermediary acts for payment, and "merely introducing" doesn't count [IE8 reg. 5] | No duty found while GrantEd earns nothing | Never take a commission or a referral fee without advice. UK credit broking rules weren't checked |
| 19 | What AWS itself records about visits | Can't be known yet | Check once the server exists, and put it in the notice. The setup script turns on no traffic logs |
| 20 | Administrators can still skip the required checks on GitHub | **Good practice** [G32] | Owner: one setting |
| 21 | College names could suggest endorsement | **Good practice** | Use names only, as now, with no logos. Say that no provider is connected with GrantEd |

## Checked, and no action found

- **Cookies and trackers.** Storing or reading things on a device needs consent unless it's strictly necessary for a service the user asked for [IE9 reg. 5(3) to 5(5)]. The DPC applies that to browser storage too, whether or not it's personal data. GrantEd sets no cookies, and stores one thing:
  - **In the tab:** the answers so far, and that the privacy step was seen. We read this as strictly necessary: it starts after the student presses the button, and it ends with the tab. The DPC describes the exemption in narrow words, so this is our reading and not a certainty.

  **No banner is needed, and adding one would mislead.** Any analytics, embedded video or outside font would reopen this.
- **Automated decisions.** People have rights over decisions made only by a machine that have a legal or similarly significant effect [G22, UK22A–22D]. In the SCHUFA case, a score counted as a decision because a lender drew strongly on it [C3]. Nobody receives GrantEd's result except the student, and the provider decides afresh. So the rule doesn't appear to apply. **It would if a college ever used GrantEd's results.** Matching may still be "profiling" [G4(4)], so the notice explains it.
- **The engine isn't an AI system.** The AI Act leaves out rules "defined solely by natural persons" [AI recital 12]. Claude helped to write the rules, so this isn't beyond argument, but the engine itself infers nothing: the same answers always give the same result.
- **Data protection officer.** Not required: not a public body, and no large-scale monitoring or special category data [G37(1)]. "Large scale" has no fixed number, so check again if GrantEd grows.
- **Digital Services Act.** It covers services that carry or host other people's content [DSA3(g)]. GrantEd has none.
- **Consumer contracts.** Nothing is sold, and data used only to supply a service doesn't count as payment for it [IE10].
- **Accounts and deletion.** There are none in v1.0. Accounts would change nearly every finding here, so they need a new assessment first.

## Data leaving Ireland

- **AWS** is planned in Dublin. AWS says it keeps content in the region the customer chooses [A1]. Its parent is American, so a remote chance of access from the US remains. That's covered by standard contract clauses in AWS's terms, and by the EU–US Data Privacy Framework [DPF] if AWS is certified, which we didn't confirm. An appeal against the framework (C‑703/25 P) was still open in October 2026, according to commentary.
- **Northern Ireland and back.** The Commission has extended its decision that UK law protects data well enough until December 2031 [EC1].
- **GitHub** holds code, research and images. No student's answer goes there.
- **Gmail** will receive whatever students write. The owner chose it on 31 December, and the notice says so. **A free account has a cost:** Google [says](https://support.google.com/policies/answer/9130371) that it doesn't offer a data processing agreement for free Gmail, and isn't a data processor for it (read as a search result). So Google would handle those messages under its own terms, and not only on our instructions. We didn't find a rule that forbids it, but it makes [G28] harder to show. Google Workspace, which costs money, comes with such an agreement. Asking people not to send personal details lowers the risk either way.

## How long things are kept

| Data | Limit |
| --- | --- |
| Answers | Not kept by us. On the student's own device, until the tab closes |
| IP addresses | Seconds, in memory. Plus whatever AWS keeps (finding 19) |
| Messages from students | **To decide.** Suggested: delete 12 months after the last reply, and at once if someone sends documents or medical details |
| Breach and complaint records | **To decide.** Suggested: 3 years, without names where possible |

The two suggestions are ours. The law asks for a justified limit and gives no number [G5(1)(e)].

## What happens next

`launch-checklist.md` lists what's left, who does it, and what blocks the launch. The owner's three decisions from this review ended like this:

1. **The disability question:** kept, with consent of its own.
2. **Who's responsible:** half settled. There's a mailbox only for GrantEd. The owner doesn't want their name on the site. That's settled for the locked version, which doesn't need it (ADR 0014), and open for a launch to students (finding 2).
3. **Northern Ireland:** later. The first launch is in the Republic only.

## What needs a qualified person

The public texts don't settle these. A solicitor or data protection adviser would need to:

1. Confirm that UK law doesn't reach a site that no longer aims at Northern Ireland, though it can be opened there.
2. Confirm legitimate interests as the basis for private but ordinary answers, when the rules could run in the browser (findings 3 and 10).
3. Approve the consent wording, and say whether consent can be shown without keeping a record of it (finding 1).
4. Say whether the owner is a "trader" or a "service provider", personally liable for wrong guidance, and which address must be published (findings 13 and 17).
5. Say whether the AI Act's duties reach a one-person project (finding 11).
6. Before a launch in Northern Ireland: the representative, the fee and the ICO's Children's Code (findings 4, 5 and 8).

**Data protection officer:** not required in our reading. An independent read of the finished impact assessment would still be worth more than this document, because Claude wrote much of what it's assessing.

## What couldn't be established

- **How the live server behaves.** There isn't one.
- **What AWS records,** and whether its current terms match its web pages.
- **The ICO's current pages in full.** Its site refuses automatic visits, so its guidance was read only as search results. Those showed pages of different ages, some marked as under review.
- **How many users will be under 18.** GrantEd doesn't measure visitors.
- **The Commission's guidelines on AI labels** (C/2026/6005). Only commentary about them could be read.
- **Case law** beyond the four judgments below. UK copyright, UK credit broking and negligence weren't researched.

**Coming changes.** The EU's "Digital Omnibus" would change parts of the GDPR and the cookie rules. By October 2026 it was still being negotiated, so nothing here relies on it. Check this document again before launch, and whenever a question, a host or an outside service changes.

## Sources

Read on 31 Dec 2026. "Read" means that the cited provisions were read in the official text, not the whole law.

**European Union (read, from the Publications Office)**

- **[G…]** [GDPR, Regulation (EU) 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679/oj). The number is the article
- **[AI]** [AI Act, Regulation (EU) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj): Articles 2(10), 3 and 50(4), recital 12. **[AO]** [Regulation (EU) 2026/1744](https://eur-lex.europa.eu/eli/reg/2026/1744/oj), which amends it
- **[DSA…]** [Digital Services Act, Regulation (EU) 2022/2065](https://eur-lex.europa.eu/eli/reg/2022/2065/oj), Article 3. **[DPF]** [Decision (EU) 2023/1795](https://eur-lex.europa.eu/eli/dec_impl/2023/1795/oj)
- **Judgments of the Court of Justice:** **[C1]** Breyer, C‑582/14, paragraph 49. **[C2]** Lindenapotheke, C‑21/23, paragraphs 83 to 90, which follows C‑184/20, Vyriausioji tarnybinės etikos komisija. **[C3]** SCHUFA, C‑634/21

**Ireland (read, from the Irish Statute Book)**

- **[IE]** [Data Protection Act 2018](https://www.irishstatutebook.ie/eli/2018/act/7/enacted/en/print), sections 29 to 31, and the [commencement table](https://www.irishstatutebook.ie/eli/isbc/2018_7.html), which lists section 30 as "not yet commenced"
- **[IE2]** [Equal Status Act 2000](https://www.irishstatutebook.ie/eli/2000/act/8/enacted/en/print). **[IE3]** [S.I. 636/2023](https://www.irishstatutebook.ie/eli/2023/si/636/made/en/print), accessibility. **[IE4]** [S.I. 358/2020](https://www.irishstatutebook.ie/eli/2020/si/358/made/en/print), public bodies' websites
- **[IE5]** [Consumer Protection Act 2007](https://www.irishstatutebook.ie/eli/2007/act/19/enacted/en/print). **[IE6]** [Copyright and Related Rights Act 2000](https://www.irishstatutebook.ie/eli/2000/act/28/enacted/en/print). **[IE7]** [S.I. 68/2003](https://www.irishstatutebook.ie/eli/2003/si/68/made/en/print), electronic commerce
- **[IE8]** [S.I. 571/2026](https://www.irishstatutebook.ie/eli/2026/si/571/made/en/print), consumer credit. **[IE9]** [S.I. 336/2011](https://www.irishstatutebook.ie/eli/2011/si/336/made/en/print), ePrivacy. **[IE10]** [Consumer Rights Act 2022](https://www.irishstatutebook.ie/eli/2022/act/37/enacted/en/print), definition of "digital service contract"
- These are mostly the texts as first passed. Later amendments weren't all checked

**United Kingdom (read, from legislation.gov.uk)**

- **[UK…]** [UK GDPR](https://www.legislation.gov.uk/eur/2016/679/contents). The number is the article. Recital 23 was read in the EU version
- **[U1]** [S.I. 2018/480](https://www.legislation.gov.uk/uksi/2018/480/contents), the fee. **[U2]** [Data Protection Act 2018](https://www.legislation.gov.uk/ukpga/2018/12/contents), section 164A, added by the [Data (Use and Access) Act 2025](https://www.legislation.gov.uk/ukpga/2025/18/contents), section 103
- **[U3]** [Disability Discrimination Act 1995](https://www.legislation.gov.uk/ukpga/1995/50/section/19), section 19. **[U4]** [Digital Markets, Competition and Consumers Act 2024](https://www.legislation.gov.uk/ukpga/2024/13/part/4/chapter/1), Part 4, chapter 1, read in part. **[U5]** [S.I. 2003/2426](https://www.legislation.gov.uk/uksi/2003/2426/contents), PECR

**Regulators**

- **[D1]** [DPC list of cases that need an impact assessment](https://www.dataprotection.ie/en/organisations/know-your-obligations/data-protection-impact-assessments), read. **[D2]** [DPC sample template](https://www.dataprotection.ie/sites/default/files/uploads/2024-11/Sample-DPIA-Template-EN.pdf), read
- **[D3]** [DPC Fundamentals for children's data](https://www.dataprotection.ie/sites/default/files/uploads/2021-12/Fundamentals%20for%20a%20Child-Oriented%20Approach%20to%20Data%20Processing_FINAL_EN.pdf), read in part. **[D4]** [DPC guidance on legal bases](https://www.dataprotection.ie/sites/default/files/uploads/2020-04/Guidance%20on%20Legal%20Bases.pdf), read in part. DPC guides on [records](https://www.dataprotection.ie/sites/default/files/uploads/2023-04/Records%20of%20Processing%20Activities%20%28RoPA%29%20under%20Article%2030%20GDPR.pdf), [breaches](https://www.dataprotection.ie/sites/default/files/uploads/2019-10/Data%20Breach%20Notification_Practical%20Guidance_Oct19.pdf) and [cookies](https://www.dataprotection.ie/sites/default/files/uploads/2020-04/Guidance%20note%20on%20cookies%20and%20other%20tracking%20technologies.pdf), read in part
- **[E1]** [EDPB Guidelines 05/2020 on consent](https://www.edpb.europa.eu/system/files/documents/files/file1/edpb_guidelines_202005_consent_en.pdf) and **[E2]** [EDPB Guidelines 3/2018 on territorial scope](https://www.edpb.europa.eu/sites/default/files/files/file1/edpb_guidelines_3_2018_territorial_scope_after_public_consultation_en_1.pdf), read in part. The EDPB doesn't guide the UK, but the ICO points to [E2] for the word "occasional"
- **ICO, search results only:** **[I1]** [territorial scope](https://ico.org.uk/media2/migrated/4031113/ic-327905-y2y5-knowledge-hub-territorial-scope.pdf) and [transfers from the EEA](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/international-transfers/receiving-personal-information-from-the-eea/). **[I2]** [the fee](https://ico.org.uk/for-organisations/data-protection-fee/data-protection-fee/). **[I3]** [who the Children's Code covers](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/childrens-information/childrens-code-guidance-and-resources/age-appropriate-design-a-code-of-practice-for-online-services/services-covered-by-this-code/)

**Others, search results only:** **[A1]** AWS on its [data processing terms](https://aws.amazon.com/compliance/gdpr-center/) and [where data is kept](https://aws.amazon.com/compliance/eu-data-protection/). **[EC1]** the European Commission's December 2025 announcement on UK adequacy (IP/25/3059). The state of the Data Privacy Framework appeal and of the Digital Omnibus comes from news and law-firm pages.
