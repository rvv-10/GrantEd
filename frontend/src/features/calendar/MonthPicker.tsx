import { Link } from 'react-router'
import { Icon } from '../../components/Icon'
import { monthName, shortDate } from '../../words'
import { entriesIn, isOpenIn, type Dated } from './calendar'
import styles from './Calendar.module.css'

type Props = {
  dated: Dated[]
  months: string[]
  now: string
  month: string
  onMonth: (month: string) => void
}

/** The calendar on a phone: tap a month to see what opens or closes in it. */
export function MonthPicker({ dated, months, now, month, onMonth }: Props) {
  const entries = entriesIn(dated, month, now)
  const thisMonth = now.slice(0, 7)
  return (
    <div className={styles.small}>
      <fieldset className={styles.picker}>
        <legend className="visually-hidden">Choose a month</legend>
        {months.map((each) => {
          const number = dated.filter((item) => isOpenIn(item, each)).length
          const isNow = each === thisMonth
          return (
            <button
              key={each}
              type="button"
              aria-pressed={each === month}
              className={isNow ? styles.thisMonth : each < thisMonth ? styles.past : undefined}
              onClick={() => onMonth(each)}
            >
              <span aria-hidden="true">{monthName(each, 'short')}</span>
              <b aria-hidden="true">{number || '–'}</b>
              <span className="visually-hidden">
                {monthName(each)}
                {isNow && ', this month'}: {number || 'no'} {number === 1 ? 'scheme' : 'schemes'}
              </span>
            </button>
          )
        })}
      </fieldset>
      <div className={styles.month} aria-live="polite">
        <h3>
          {monthName(month)} <small>{entries.length || 'nothing'} open</small>
        </h3>
        {entries.length === 0 ? (
          <p className="muted">Nothing with a date this month.</p>
        ) : (
          <ul role="list">
            {entries.map(({ id, name, day, word, isThisMonth }) => (
              <li key={id}>
                <Link to={`/schemes/${id}`}>
                  <span
                    aria-hidden="true"
                    className={`${styles.leaf} ${isThisMonth ? styles.soon : ''}`}
                  >
                    <b>{Number(day.slice(8))}</b>
                    {monthName(day, 'short')}
                  </span>
                  <span className={styles.entry}>
                    <b>{name}</b>{' '}
                    <span className="muted">
                      {word} {shortDate(day, now)}
                    </span>
                  </span>
                  <Icon sign="arrow" />
                </Link>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  )
}
