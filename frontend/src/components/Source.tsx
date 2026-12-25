import type { Reason } from '../services/api'
import styles from './Source.module.css'

type Quoted = Pick<Reason, 'basis' | 'source' | 'locator' | 'quote'>

/** Where something comes from and, if asked, the page's own words. */
export function Source({ of: item, withQuote }: { of: Quoted; withQuote?: boolean }) {
  return (
    <>
      {withQuote && <q className={styles.quote}>{item.quote}</q>}
      <span className={styles.source}>
        {item.basis === 'interpretation' &&
          'This is how GrantEd reads the page, not its own words. '}
        Source: <a href={item.source.url}>{item.source.title}</a>
        {withQuote && `, under “${item.locator}”`}
      </span>
    </>
  )
}
