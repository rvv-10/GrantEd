import { Source } from '../../components/Source'
import type { Reason } from '../../services/api'
import styles from './Results.module.css'

/** Conditions or checks, each with the page it came from and, if asked, the page's own words. */
export function Reasons({ items, withQuotes }: { items: Reason[]; withQuotes?: boolean }) {
  return (
    <ul className={styles.reasons}>
      {items.map((reason) => (
        <li key={reason.id}>
          {reason.plain_english}
          <Source of={reason} withQuote={withQuotes} />
          {reason.note && (
            <span className={styles.note}>
              {reason.note.text} <Source of={reason.note} withQuote={withQuotes} />
            </span>
          )}
        </li>
      ))}
    </ul>
  )
}
