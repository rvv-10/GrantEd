import type { Assessment, Result } from '../../services/api'
import { mainWindow, standing } from '../../words'
import type { Filterable, Placed } from '../schemes/filters'
import type { CardScheme } from '../schemes/SchemeCard'

/** How the answers fit a scheme, best first. The engine decides it: this only gives it a name. */
export const FITS = ['likely', 'could', 'open', 'over', 'exception', 'no'] as const
export type Fit = (typeof FITS)[number]

/** One scheme. A student and a parent can each have a result for it, and so can two years. */
export type Found = Placed<Filterable & CardScheme> & {
  fit: Fit
  best: Result
  results: Result[]
}

const FIT_OF: Record<Result['group'], Fit> = {
  likely_eligible: 'likely',
  potentially_eligible: 'could',
  more_information_needed: 'open',
  not_matched: 'no',
}

export function fitOf({ group, near_limit, needs_exception }: Result): Fit {
  if (near_limit) return 'over'
  return needs_exception ? 'exception' : FIT_OF[group]
}

/** A single entry for each scheme, with the result that's most use to the student. */
export function findSchemes({ results }: Assessment, now: string): Found[] {
  const found = new Map<string, Found>()
  for (const result of results) {
    const { scheme_id: id, windows, year } = result
    const next: Found = {
      scheme: { ...result, id },
      standing: standing(result, year, now),
      closes: mainWindow(windows)?.closes_on ?? null,
      fit: fitOf(result),
      best: result,
      results: [result],
    }
    const before = found.get(id)
    const both = [...(before?.results ?? []), result]
    found.set(id, { ...(before && !isBetter(next, before) ? before : next), results: both })
  }
  return [...found.values()]
}

function isBetter(one: Found, other: Found): boolean {
  const order = ({ fit, standing: { state } }: Found) =>
    FITS.indexOf(fit) * 2 + Number(state === 'closed')
  return order(one) < order(other)
}

/** How much of the rule the answers already meet, from 0 to 1. */
const met = ({ best: { lines } }: Found) =>
  lines.filter(({ mark }) => mark === 'yes').length / Math.max(lines.length, 1)

/** What there's something to do about today: the nearest deadline first, then the closest fit. */
export function toActOn(found: Found[]): Found[] {
  return found
    .filter(
      ({ standing: { state }, best }) =>
        state === 'now' && mainWindow(best.windows)?.status !== 'no_dates',
    )
    .toSorted(
      (one, other) =>
        (one.closes ?? '9').localeCompare(other.closes ?? '9') || met(other) - met(one),
    )
}

/** What doesn't fit, each thing once, with anything more the official page says about it. */
export function whatDoesNotFit({ results }: Found): { who: Result['claimant']; words: string }[] {
  const seen = new Set<string>()
  return results.flatMap(({ claimant, unmet }) =>
    unmet.flatMap(({ plain_english, note }) => {
      const words = [plain_english, note?.text].filter(Boolean).join(' ')
      if (seen.has(words)) return []
      seen.add(words)
      return [{ who: claimant, words }]
    }),
  )
}

/** The calendar has room for these. What's still to come goes before what has closed. */
export function forCalendar(fitting: Found[], most = 8): Found[] {
  const order = { now: 0, soon: 1, unsure: 2, closed: 3 }
  const ordered = fitting.toSorted(
    (one, other) =>
      order[one.standing.state] - order[other.standing.state] ||
      (one.closes ?? '9').localeCompare(other.closes ?? '9'),
  )
  const those = (isDated: boolean) =>
    ordered.filter(({ closes }) => Boolean(closes) === isDated).slice(0, most)
  return [...those(true), ...those(false)]
}
