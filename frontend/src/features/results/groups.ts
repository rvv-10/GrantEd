import type { Result } from '../../services/api'

type Section = Result['group'] | 'near_limit' | 'by_exception'

/** `Record` needs every group, so a new one in the API stops the build until it has words. */
const WORDS: Record<Section, { title: string; meaning: string } | null> = {
  likely_eligible: {
    title: 'Likely eligible',
    meaning: 'Your answers meet every condition GrantEd checks.',
  },
  potentially_eligible: {
    title: 'Potentially eligible',
    meaning:
      'Your answers fit. The provider still has to decide, or check something GrantEd can’t.',
  },
  more_information_needed: {
    title: 'More information needed',
    meaning: 'GrantEd can’t tell yet, because of a question that’s still open.',
  },
  near_limit: {
    title: 'Over the income limit',
    meaning:
      'Everything else fits. If you’re only just over, ask the provider before you give up on it.',
  },
  by_exception: {
    title: 'Only if an exception applies',
    meaning:
      'Something you said doesn’t fit, but these schemes make exceptions. The provider decides.',
  },
  not_matched: null, // named at the bottom, not shown as cards
}

/** In the order a student sees them. */
const ORDER: Section[] = [
  'likely_eligible',
  'potentially_eligible',
  'more_information_needed',
  'near_limit',
  'by_exception',
]

function sectionOf({ group, near_limit, needs_exception }: Result): Section {
  if (near_limit) return 'near_limit'
  return needs_exception ? 'by_exception' : group
}

export function inSections(results: Result[]) {
  return ORDER.flatMap((section) => {
    const words = WORDS[section]
    const found = results.filter((result) => sectionOf(result) === section)
    return words && found.length > 0 ? [{ section, ...words, found }] : []
  })
}

/** Schemes that fit nobody in the household: one can have a result for the student and a parent. */
export function notMatched(results: Result[]): Result[] {
  const matched = new Set(
    results
      .filter((result) => sectionOf(result) !== 'not_matched')
      .map(({ scheme_id }) => scheme_id),
  )
  return results.filter(({ scheme_id }) => !matched.has(scheme_id))
}
