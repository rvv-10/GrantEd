import { Icon } from './Icon'
import styles from './Mark.module.css'

export type Outcome = 'yes' | 'maybe' | 'no'

/** A tick, a question mark or a cross in a circle. The words beside it say the same. */
export function Mark({ outcome, className }: { outcome: Outcome; className?: string }) {
  return (
    <span className={`${styles.mark} ${styles[outcome]} ${className ?? ''}`} aria-hidden="true">
      <Icon sign={outcome} size={14} />
    </span>
  )
}
