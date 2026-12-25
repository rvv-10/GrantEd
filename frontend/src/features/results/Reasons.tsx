import type { Reason } from '../../services/api'
import styles from './Results.module.css'

/** Conditions or checks, each with the page it came from and, if asked, the page's own words. */
export function Reasons({ items, withQuotes }: { items: Reason[]; withQuotes?: boolean }) {
  return (
    <ul className={styles.reasons}>
      {items.map(({ id, plain_english, basis, quote, locator, source }) => (
        <li key={id}>
          {plain_english}
          {withQuotes && <q className={styles.quote}>{quote}</q>}
          <span className={styles.source}>
            {basis === 'interpretation' &&
              'This is how GrantEd reads the page, not its own words. '}
            Source: <a href={source.url}>{source.title}</a>
            {withQuotes && `, under “${locator}”`}
          </span>
        </li>
      ))}
    </ul>
  )
}
