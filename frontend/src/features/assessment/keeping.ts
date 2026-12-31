/**
 * A copy of the answers for this tab only, so reloading loses nothing (ADR 0013). It's
 * `sessionStorage`: the browser clears it with the tab, and no other tab can read it. Nothing is
 * kept on our server, and nothing outlives the session.
 *
 * An answer about health is never written, even here.
 */
import type { Step } from './steps'

const KEY = 'granted.answers'
const VERSION = 2 // raise it when the shape below changes. An older entry is then deleted, not guessed at

export type Kept = {
  steps: Step[]
  notice: string | null // the date of the privacy notice they've seen
}
type Entry = Kept & { version: number }

/** What this tab holds. Anything damaged is deleted on the way. */
export function readKept(): Kept {
  const text = storage()?.getItem(KEY)
  if (text) {
    try {
      const { version, steps, notice } = JSON.parse(text) as Entry
      if (version === VERSION && steps.every(isWhole)) return { steps, notice }
    } catch {
      // Not ours, or cut short. It's deleted below.
    }
    storage()?.removeItem(KEY)
  }
  return { steps: [], notice: null }
}

/** If the browser refuses, such as when its storage is turned off, only a reload loses them. */
export function writeKept({ steps, notice }: Kept) {
  const entry: Entry = { version: VERSION, steps: steps.filter(isSafeToKeep), notice }
  try {
    storage()?.setItem(KEY, JSON.stringify(entry))
  } catch {
    storage()?.removeItem(KEY) // or an older set of answers would be left behind
  }
}

const isSafeToKeep = ({ question, answer }: Step) => !(question.needs_consent && 'value' in answer)

const isWhole = ({ question, answer }: Step) =>
  typeof question.name === 'string' &&
  Array.isArray(question.choices) &&
  ('value' in answer || 'skipped' in answer)

/** If the browser blocks storage for this site, just naming it throws. */
function storage(): Storage | null {
  try {
    return window.sessionStorage
  } catch {
    return null
  }
}
