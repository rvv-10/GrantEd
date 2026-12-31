/**
 * Where answers wait between visits (ADR 0012). It's always this browser, and never our server.
 *
 * - This tab, by itself: `sessionStorage`, so reloading loses nothing. The browser clears it with the tab.
 * - This device, only if the student asks: `localStorage`, for 30 days after their last change.
 *
 * An answer about health is never written to either.
 */
import type { Step } from './steps'

export const DAYS_KEPT = 30
const DAY = 24 * 60 * 60 * 1000
const KEY = 'granted.answers'
const VERSION = 1 // raise it when the shape below changes. An older entry is then deleted, not guessed at

export type Kept = {
  steps: Step[]
  notice: string | null // the date of the privacy notice they've seen
  until: number | null // when it's deleted from this device. null: only this tab has it
}
type Entry = Kept & { version: number }

export const inThirtyDays = (now = Date.now()) => now + DAYS_KEPT * DAY

/** What this browser holds. Anything out of date or damaged is deleted on the way. */
export function readKept(now = Date.now()): Kept {
  const device = readEntry(storage('localStorage'))
  // `!(… > now)` and not `… <= now`: a date that isn't a number counts as over too.
  const isOver = device !== null && !((device.until ?? 0) > now)
  if (isOver) storage('localStorage')?.removeItem(KEY)
  const found = readEntry(storage('sessionStorage')) ?? (isOver ? null : device)
  return found
    ? { steps: found.steps, notice: found.notice, until: found.until }
    : { steps: [], notice: null, until: null }
}

/** False if the browser refused, such as when its storage is full or turned off. */
export function writeKept({ steps, notice, until }: Kept): boolean {
  const entry: Entry = { version: VERSION, steps: steps.filter(isSafeToKeep), notice, until }
  try {
    storage(until === null ? 'sessionStorage' : 'localStorage')!.setItem(KEY, JSON.stringify(entry))
  } catch {
    return false
  }
  if (until !== null) storage('sessionStorage')?.removeItem(KEY) // one copy, not two
  return true
}

export function deleteKept() {
  storage('localStorage')?.removeItem(KEY)
  storage('sessionStorage')?.removeItem(KEY)
}

/** True if another tab has just deleted what's kept on this device. */
export function wasDeletedElsewhere({ key, newValue }: StorageEvent): boolean {
  return (key === KEY || key === null) && newValue === null
}

const isSafeToKeep = ({ question, answer }: Step) => !(question.needs_consent && 'value' in answer)

function readEntry(from: Storage | null): Entry | null {
  const text = from?.getItem(KEY)
  if (!text) return null
  try {
    const entry = JSON.parse(text) as Entry
    if (entry.version === VERSION && entry.steps.every(isWhole)) return entry
  } catch {
    // Not ours, or cut short. It's deleted below.
  }
  from?.removeItem(KEY)
  return null
}

const isWhole = ({ question, answer }: Step) =>
  typeof question.name === 'string' &&
  Array.isArray(question.choices) &&
  ('value' in answer || 'skipped' in answer)

/** If the browser blocks storage for this site, just naming it throws. */
function storage(name: 'localStorage' | 'sessionStorage'): Storage | null {
  try {
    return window[name]
  } catch {
    return null
  }
}
