import { Icon } from './Icon'
import styles from './Mark.module.css'

export type Outcome = 'yes' | 'maybe' | 'no' | 'open'

/** A tick, a question mark, a cross or an empty circle. The words beside it say the same. */
export function Mark({ outcome, className }: { outcome: Outcome; className?: string }) {
  return (
    <span className={`${styles.mark} ${styles[outcome]} ${className ?? ''}`} aria-hidden="true">
      {outcome !== 'open' && <Icon sign={outcome} size={14} />}
    </span>
  )
}
