import type { Outcome } from '../../components/Mark'
import type { Line } from '../../services/api'

/** How the API's marks look, and what they're called. */
export const MARKS: Record<Line['mark'], { outcome: Outcome; words: string }> = {
  yes: { outcome: 'yes', words: 'matched' },
  no: { outcome: 'no', words: 'not matched' },
  ask: { outcome: 'maybe', words: 'for the provider' },
  open: { outcome: 'open', words: 'not answered' },
}
