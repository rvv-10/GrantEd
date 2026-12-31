import type { Problem } from '../services/api'

/** What to tell a student when a request fails. */
export const MESSAGES: Record<Problem, { title: string; advice: string }> = {
  unreachable: {
    title: "We can't reach GrantEd",
    advice: 'Check your internet connection, then try again.',
  },
  unavailable: {
    title: "GrantEd isn't available right now",
    advice: 'This is a problem on our side. Please try again in a few minutes.',
  },
  not_found: {
    title: "We can't find that",
    advice: 'The link may be old, or it may have been typed incorrectly.',
  },
  refused: {
    title: 'Something went wrong',
    advice: 'This is a problem on our side. Reloading the page may help.',
  },
  unexpected: {
    title: 'Something went wrong',
    advice: 'This is a problem on our side. Trying again may help.',
  },
}
