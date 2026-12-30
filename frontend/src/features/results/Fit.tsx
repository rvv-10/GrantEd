import type { Found, Fit as FitName } from './found'
import styles from './Results.module.css'

/** The same words as on the How it works page. */
const WORDS: Record<FitName, string> = {
  likely: 'Looks like a fit',
  could: 'Could fit',
  open: 'Could fit',
  over: 'Over the limit',
  exception: 'Needs an exception',
  no: 'Didn’t match',
}

/** How many of a scheme's requirements the answers meet: in words, and as a row of bars. */
export function Fit({ of: { fit, best } }: { of: Found }) {
  const met = best.lines.filter(({ mark }) => mark === 'yes').length
  return (
    <div className={styles.fit}>
      <p>
        <strong>{WORDS[fit]}</strong>
        <span className="muted">
          {met} of {best.lines.length} matched
        </span>
      </p>
      <div className={styles.bars} aria-hidden="true">
        {best.lines.map((_, position) => (
          <i key={position} data-met={position < met} />
        ))}
      </div>
      {best.claimant === 'parent' && <p className="muted">If your parent claims it</p>}
    </div>
  )
}
