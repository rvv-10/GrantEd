# Frontend

The GrantEd website: React, TypeScript and Vite.

**Status:** a home page, a list of schemes from the API, and pages for errors and unknown addresses (Day 15, tested). The questionnaire is Day 16. Not deployed.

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
| `npm run lint`   | Finds likely mistakes, including accessibility ones |
| `npm run format` | Formats the code                                    |
| `npm run build`  | Checks the types, then builds the site into `dist/` |
| `npm run types`  | Rewrites `src/types/api.ts` from `openapi.json`     |

When the API changes, first run `python -m scripts.export_openapi` in `backend/`, then `npm run types` here. CI fails if either file is out of date.

## Where things are

```
src/
├── main.tsx       # starts the app
├── routes.tsx     # which page each address shows, and what it loads first
├── labels.ts      # the words students see for the API's codes
├── pages/         # one file per page
├── components/    # shared pieces: layout, headings, errors
├── services/      # the only code that calls the API
├── styles/        # design tokens, and defaults for plain HTML
└── types/         # generated from the API. Never edited by hand
```

`features/assessment/` and `features/results/` arrive with the questionnaire and the results.

## Decisions

| Decision                                     | Why                                                                      | Instead of                                                      |
| -------------------------------------------- | ------------------------------------------------------------------------ | --------------------------------------------------------------- |
| React Router loads the data                  | It gives loading, errors and cancelled requests in one place             | TanStack Query: its cache isn't needed for a few small requests |
| Plain CSS with design tokens and CSS Modules | No dependency, and class names can't clash between files                 | Tailwind                                                        |
| API types are generated                      | A changed API breaks the build, not the page                             | Types written by hand, which drift                              |
| The site and API share one address           | No CORS settings. Vite forwards `/api` now, and Caddy will in production | Two addresses                                                   |
| The heading font is part of the site         | A font from Google would send every visitor's IP address there           | Google Fonts                                                    |
| TypeScript 5.9                               | The type generator doesn't support 6 or 7 yet                            | The newest version                                              |

Answers will live in component state only. Nothing goes in `localStorage` or the address bar (ADR 0001).
