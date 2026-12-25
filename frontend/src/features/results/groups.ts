import type { Result } from '../../services/api'

type Group = Result['group']

/** `Record` needs every group, so a new one in the API stops the build until it has words. */
const GROUPS: Record<Group, { title: string; meaning: string } | null> = {
  likely_eligible: {
    title: 'Likely eligible',
    meaning: 'Your answers meet every condition GrantEd checks.',
  },
  potentially_eligible: {
    title: 'Potentially eligible',
    meaning: 'The provider has to decide, or check something GrantEd can’t.',
  },
  more_information_needed: {
    title: 'More information needed',
    meaning: 'GrantEd can’t tell yet, because of a question that’s still open.',
  },
  not_matched: null, // counted, not listed (docs/eligibility-engine.md)
}

/** In the order a student sees them. */
const ORDER: Group[] = ['likely_eligible', 'potentially_eligible', 'more_information_needed']

export const SHOWN_GROUPS = ORDER.flatMap((group) => {
  const words = GROUPS[group]
  return words ? [{ group, ...words }] : []
})
