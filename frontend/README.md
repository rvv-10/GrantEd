# Frontend

The GrantEd website: React, TypeScript and Vite.

**Status:** a home page and pages for errors and unknown addresses (Day 15), the questionnaire (Day 16), the results (Days 17 and 18), and the schemes with search, filters and a page each (Day 19). Reviewed on phones, by keyboard and with a screen reader (Day 20). The new design is on every page (30 Dec). All tested. Not deployed.

## Run it

You need Node.js (the LTS version from https://nodejs.org) and the API running on port 8000 (see the [main README](../README.md)). From `frontend/`:

```bash
npm ci
```

```bash
npm run dev
```

Then open http://localhost:5173.

| Command          | What it does                                        |
| ---------------- | --------------------------------------------------- |
| `npm test`       | Runs the tests. No API needed                       |
| `npm run e2e`    | Runs the end-to-end tests (see below)               |
| `npm run lint`   | Finds likely mistakes, including accessibility ones |
| `npm run format` | Formats the code                                    |
| `npm run build`  | Checks the types, then builds the site into `dist/` |
| `npm run types`  | Rewrites `src/types/api.ts` from `openapi.json`     |

When the API changes, first run `python -m scripts.export_openapi` in `backend/`, then `npm run types` here. CI fails if either file is out of date.

### End-to-end tests

They use the built site in a real browser, with the real API, database and research, at desktop and phone sizes. A made-up student does the whole assessment, skips everything, changes an answer, goes back, loses the connection and finds a scheme. They also try the home page, How it works and the page for unknown addresses at five widths and with text at 200%, and check that no answer ends up in the address, a cookie or the browser's storage, and run axe on each page.

Install the browser once:

```bash
npx playwright install chromium
```

Then, with the API running and `GRANTED_PREVIEW_VERIFIED=true`:

```bash
npm run e2e
```

Or test the containers, if `docker compose up --build` is running. CI does this, and it adds three tests of what only Caddy does:

```bash
E2E_SITE=http://localhost:8080 npm run e2e
```

They run in Chromium. `E2E_BROWSER=firefox` or `E2E_BROWSER=webkit` (close to Safari) picks another, once `npx playwright install` has it. GitHub runs both when the website changes, and every week.

## Where things are

```
src/
├── main.tsx       # starts the app
├── routes.tsx     # which page each address shows, and what it loads first
├── labels.ts      # the words students see for the API's codes
├── kinds.ts       # the six kinds of support, and their names in an address
├── words.ts       # dates and amounts in words
├── pages/         # one file per page
├── features/      # bigger parts: assessment/ (the questionnaire), calendar/, results/ and schemes/
├── components/    # shared pieces: layout, headings, panels, photos, icons, errors
├── assets/photos/ # the photos, and who took them
├── testing.tsx    # shared by the tests
├── services/      # the only code that calls the API
├── styles/        # design tokens, plain HTML, then panels and controls that many pages share
└── types/         # generated from the API. Never edited by hand
e2e/               # the end-to-end tests
```

## How the design works

The owner approved it as a prototype on 30 Dec 2026, called "Panels in Ice, refined". The site follows it, and a change to how it looks is the owner's to ask for.

- **Everything is a panel.** `panels.css` has four surfaces: `frost` (white), `pane` (see-through), `glacier` (pale blue) and `petrol` (dark). A surface sets the colours for whatever is on it, so a button or a link never has to ask where it is.
- **Cut corners** are drawn by `Notched`. It measures what sits in the corner and clips the panel around it with one path from `notch.ts`. CSS can't cut a rounded corner out of a photo in every browser yet.
- **The logo is "The fit",** chosen by the owner on 31 Dec 2026: a frame shaped like a G, and the one piece that fits it. `Logo.tsx` draws it, and takes its colour from where it sits. `public/` holds the tab icon and the one for a phone's home screen. On a small phone, the header drops the name once "Results" is in the menu. The letters are outlines of Geologica, whose licence allows that.
- **Nothing on the home page is typed in by hand.** Amounts, dates and "open now" come from the API, so they can't disagree with a scheme's page. The only fixed parts are the six situations, a few short names for the calendar, and one quote, which a test looks for in the research.
- **The calendar never claims more than the record.** With no published opening day, a bar fades in, never lights up and isn't counted as open. It leaves out awards that only one college gives: those are in All schemes.
- **The calendar's line, label and slider** are placed from the same two numbers, so they can't drift apart.

## How the questionnaire works

1. `AssessmentPage` asks the API which questions are worth asking, and shows the first.
2. After each answer it sends the answers so far. The API replies with the questions left, and names any answer that no longer applies.
3. When none are left, `ReviewAnswers` lists every answer, each with a Change button.
4. "See my results", or "See results so far" on any question after the first, sends the answers to `/evaluate`. `ResultsPage` shows the reply.
5. Changing an answer clears the results, so old results never sit beside new answers.

`useSend` does the sending for both: one request at a time, cancelled if the student leaves, and a failure keeps every answer.

`steps.ts` holds the logic as plain functions. The browser never decides which question comes next.

- **An answer is sent as soon as it's tapped.** Only a number has a Continue button, because it takes typing. A wrong tap is easy to undo: Back shows the old answer.
- **The lines at the top are the parts, not the questions.** The number of questions left is a worst case that depends on the answers, so it only scared people.
- **"Still possible" is a count from the API,** one for each category. A scheme leaves it when the rules can no longer say yes without an exception. It says how many, not which: that's what the results are for.
- **`art.ts` holds the photos and the "why we ask" lines.** Nothing there affects a result.

## How the results are shown

- **What to act on comes first.** The heading counts it, and names three at most. Then the student's own calendar, and the same cards and groups as in All schemes. `found.ts` works out all of it from the API's reply.
- **"Looks like a fit" or "Could fit".** The first needs every answer to agree. "6 of 7 matched" counts the lines of the rule, which come from the API with a mark each: the website never judges one.
- **A scheme's own page says why.** After the questions, each line there says matched, not matched, for the provider or not answered. Below the count are the questions that would settle it.
- **What isn't a match is still explained.** "Over the income limit" stays open, with advice to ask first. "Only if an exception applies" and "didn't match" are folded, with what didn't fit. Other colleges' awards are left out and only counted.
- **"Open" appears only if the recorded dates show it,** and amounts are the recorded ones, never an estimate for this student.
- **Nothing here is in the address,** not even the type. The filters are kept in the tab's memory, apart from the ones in All schemes.

## How the schemes are browsed

- **Search and filters work in the browser.** The whole list is small, so it's fetched once and nothing a student types is sent anywhere.
- **Only the type is in the address,** as in `/schemes?type=loans`, so a list of one kind can be shared, refreshed and linked to. The rest isn't, because a search for "disability" would end up in the browser's history. `FiltersProvider` keeps it in the tab's memory, so it survives a visit to a scheme and back.
- **Choosing a type doesn't fetch the list again.** The route's `shouldRevalidate` says that only a new page needs new data.
- **Saved schemes last until the tab closes.** They're only in memory, and an empty list of them says so.
- **What a student can act on comes first:** available now, then opening soon, then closed. `standing` in `words.ts` decides which, from the recorded dates only.
- **"Your college" and "Your level" come from the rules.** The API judges every rule with only that one answer, and the filter hides a scheme only if the answer alone rules it out.
- **Search looks at the start of words,** so "rent" doesn't find "parent". It ignores accents, apostrophes and plurals.
- **A scheme's page holds every recorded quote,** folded until it's asked for. The words behind a requirement open with that requirement. All the others are under "In the official words", even one of a kind the page doesn't know.
- **One line for each thing that has to be true.** The page walks the same rule tree that the engine judges. Where there are several ways to meet something, the first is on the line and "or 2 other ways" opens the rest.

## Accessibility

The target is WCAG 2.2 AA. The Day 20 review used the keyboard only, the Orca screen reader on Linux, phone sizes down to 320 px, text at 200%, high-contrast mode, and axe on every page. **Not tested yet:** NVDA, JAWS, VoiceOver or TalkBack, a real phone, or a disabled student using the site.

What the code relies on:

- **Focus follows the page.** Only part of the page is swapped, so `Layout` moves focus to the new heading, also after the Back button. Otherwise a screen reader says nothing.
- **A question's hint is tied to its heading,** so the two are read out together.
- **A mistake is an alert.** It's a new element each time, so making the same mistake twice is read out twice. Orca never read it on multiple-choice questions before, though axe found no problem.
- **The skip link moves focus and nothing else.** Following `#main` added a history entry without a position, which jumped the student to another question.
- **Answers are buttons with a pressed state,** not radio buttons, because tapping one moves on. Arrow keys would have sent an answer by accident.
- **On a phone, the count sits in a drawer at the bottom.** `scroll-padding` keeps the keyboard's place above it, and a test tabs through a page to check.
- **College, level and place are behind "More filters".** The button says how many are on, so a hidden filter can't quietly shorten the list.
- **Lists without bullets have `role="list"`,** because [Safari ignores them otherwise](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/list-style#accessibility). The lint rule allows that one role.
- **Colour is never the only sign.** High-contrast mode replaces every colour, so anything shown by colour also has words or a shape.

## Decisions

| Decision                                     | Why                                                                                                                                           | Instead of                                                      |
| -------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------- |
| React Router loads the data                  | It gives loading, errors and cancelled requests in one place                                                                                  | TanStack Query: its cache isn't needed for a few small requests |
| Plain CSS with design tokens and CSS Modules | No dependency, and class names can't clash between files                                                                                      | Tailwind                                                        |
| API types are generated                      | A changed API breaks the build, not the page                                                                                                  | Types written by hand, which drift                              |
| The site and API share one address           | No CORS settings. Vite forwards `/api` now, and Caddy will in production                                                                      | Two addresses                                                   |
| The font (Geologica) is part of the site     | A font from Google would send every visitor's IP address there                                                                                | Google Fonts                                                    |
| The API chooses the next question            | One copy of the rules, so the website can't disagree with them                                                                                | Conditions copied into the website                              |
| Each question is an entry in browser history | The browser's Back button goes to the question before                                                                                         | Back leaving the page, and losing the answers                   |
| “Not sure” is a button, not an answer        | It's left out of the request, so it can't be mistaken for a no                                                                                | A choice with its own code in every question                    |
| Playwright for the end-to-end tests          | One tool drives every browser, starts the site and waits for the page by itself. `playwright-core` is pinned too, or axe brings a second copy | Cypress: heavier, and slower at two screen sizes                |
| TypeScript 5.9                               | The type generator doesn't support 6 or 7 yet                                                                                                 | The newest version                                              |

Answers and results are in the tab's memory (`AssessmentProvider`). `keeping.ts` has the only copy: in `sessionStorage`, for this tab until it closes (ADR 0013). It never holds the answer about disability, or any result. No answer goes in the address bar or the page title. The browser's history holds each question's position, never its answer.
