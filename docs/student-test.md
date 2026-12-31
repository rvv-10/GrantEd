# Testing with five students

Row 7 of the [launch checklist](launch-checklist.md). It takes about 25 minutes for each student, and it finds what tests can't: a word nobody understands, or a question that feels too personal.

**Not done yet.** Write what you learn at the end of this page.

## Rules

- **Nobody uses their own details.** Each student plays one of the made-up students below. Say so before they start.
- **No recording, no names and no photos.** Write only about the site: "didn't know what NFQ meant", not who said it.
- They can stop whenever they like, and nothing they say goes into GrantEd.
- Everyone should be 18 or older. Ask one person who's new to college.
- Two should use a phone. Until the site is online, that means a narrow window on your laptop.

## Before you start

Start GrantEd from the root of the repository, wait until the lines stop moving, then open http://localhost:8080:

```bash
docker compose up --build
```

Use a new private window for each student, so nothing is left from the last one.

## What to say

> I'm testing the website, not you. You're playing a made-up student, so please don't use your own details. Say what you're thinking as you go. I won't help much, because I want to see where it's confusing. You can stop at any time.

Then give them one card, and say: **"You've heard there's money out there for students. See what you can find."**

## The five students

Each is at a different college. Anything not on the card is "Not sure".

| | Aoife | Cian | Leah | Daniel | Marta |
| --- | --- | --- | --- | --- | --- |
| **College** | UCD | TU Dublin, use a phone | DCU, use a phone | Trinity | Maynooth |
| **Course** | Science, 4-year honours degree, first year | Engineering, 4-year honours degree, second year | Teaching, 4-year honours degree, second year | Law, 4-year honours degree, second year | Business, 2-year master's, part-time |
| **Age when they started** | 18 | 18 | 26 | 18 | 35 |
| **From** | Ireland, Irish | Ireland, Irish | Ireland, Irish | Ireland, Irish | EU citizen, has lived in Ireland for 6 years |
| **Household** | One dependent child, nobody else in college | No dependent children, one other person in college | One dependent child | No dependent children | Two dependent children |
| **Income before tax** | €50,000 | Over €120,000 | €20,000, with a welfare payment | €40,000 | Not sure |
| **Rent** | Lives at home | His parents pay it. An ordinary landlord | Pays it herself, with HAP | Pays it himself, ordinary landlord | Doesn't rent |
| **Also** | | His parents pay Income Tax | Pays no Income Tax | Has a disability. Pays no Income Tax | Has a degree already |

## What they should find

Tried on 31 December 2026 in a real browser, with only what's on the cards. They got between 19 and 33 questions. Dates move, so a scheme may be under a different heading by the time you test. If a name is missing, look at the answers first: one different answer can change it. Expect other schemes too. The Fund for Students with Disabilities shows for all five, because "Not sure" never rules anything out.

| | Should be in the results | Should not |
| --- | --- | --- |
| **Aoife** | Student Assistance Fund, both SUSI grants, Cothrom na Féinne. The 1916 Bursary under "Over the income limit" | Rent Tax Credit |
| **Cian** | Rent Tax Credit, claimed by his parent. Exceptional Circumstances Fund | SUSI maintenance grant |
| **Leah** | Student Assistance Fund, both SUSI grants, 1916 Bursary, DCU Access Bursary | Rent Tax Credit, because of HAP |
| **Daniel** | Fund for Students with Disabilities, Law Students' Quatercentenary Fund, both SUSI grants | Rent Tax Credit, because he pays no Income Tax |
| **Marta** | MBA Excellence Scholarship, Student Emergency Fund, Student Assistance Fund | The undergraduate SUSI grants |

## What to watch for

Stay quiet, and write down where they stop, go back, or guess.

1. **Before the questions.** Do they read "Before you start"? Ask later what they think happens to their answers.
2. **Words.** NFQ, dependent children, reckonable income, fee status.
3. **"Not sure".** Do they use it, or guess?
4. **The disability question** (Daniel). Is it clear that it's a choice, and what they're agreeing to?
5. **Length.** Where do they sigh? Do they see "See results so far"?
6. **The results.** What do they do first? Do they open a reason, or the official page?

## Ask at the end

1. What would you do next, if you were this student?
2. Did the site say that you'll get this money? (It should be a no.)
3. What happened to the answers you gave?
4. Did any question feel too private?
5. Who wrote what you read, and who checked it?
6. What nearly made you stop?

Questions 2, 3 and 5 matter most. If two students get one wrong, the wording has to change before launch.

## A phone and a screen reader

You can do these alone, in any order.

- [ ] A real iPhone and a real Android phone, once the locked preview is online: Cian's card, start to finish. On the iPhone, look at the top left corner of the results, where a test browser showed a black square
- [ ] [NVDA](https://www.nvaccess.org/download/), free, on Windows with Firefox or Chrome: Aoife's card with only the keyboard. Each question should be read out when it appears, and so should a mistake, such as letters where a number belongs

## What we learned

| Student | Where they got stuck | What they misunderstood | Fix |
| --- | --- | --- | --- |
| | | | |
