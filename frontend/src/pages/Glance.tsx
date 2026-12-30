import { useId } from 'react'
import { Link } from 'react-router'
import { Icon } from '../components/Icon'
import { Notched } from '../components/Notched'
import {
  isOpenOn,
  monthsFrom,
  nextMilestones,
  shortNames,
  sortByDates,
  yearStart,
} from '../features/calendar/calendar'
import { YearCurve } from '../features/calendar/YearCurve'
import type { ListedScheme } from '../services/api'
import { capital, count, headline, monthName, standing, today } from '../words'
import styles from './HomePage.module.css'

/** Three panels under the photo: one thing to do now, what's next, and how much is open. */
export function Glance({ schemes }: { schemes: ListedScheme[] }) {
  const now = today()
  const dates = useId()
  const open = useId()
  if (schemes.length === 0) return null

  const { dated } = sortByDates(schemes)
  const openNow = dated.filter((item) => isOpenOn(item, now)).length
  const others =
    schemes.filter((scheme) => standing(scheme, scheme.years[0], now).state === 'now').length -
    openNow
  const milestones = nextMilestones(schemes, now)
  const start = yearStart(now)

  return (
    <>
      <OpenNow schemes={schemes} now={now} />
      <section aria-labelledby={dates} className={`panel pane ${styles.next}`}>
        <h2 id={dates} className={styles.label}>
          Next dates
        </h2>
        {milestones.length === 0 && <p className="muted">Nothing with a date coming up.</p>}
        <ul role="list">
          {milestones.map(({ day, label, to }) => (
            <li key={`${day} ${label}`}>
              <Link to={to}>
                <b>
                  {Number(day.slice(8))} <small>{monthName(day, 'short')}</small>
                </b>
                <span>{label}</span>
                <Icon sign="arrow" size={18} />
              </Link>
            </li>
          ))}
        </ul>
      </section>
      <section aria-labelledby={open} className={`panel frost ${styles.open}`}>
        <h2 id={open} className={styles.label}>
          Open today
        </h2>
        <div className={styles.number}>
          <p className={styles.figure}>{openNow}</p>
          <p className="muted">
            with a closing date.
            {others > 0 && (
              <span className={styles.more}>
                {' '}
                {capital(count(others))} more you can ask about or claim now.
              </span>
            )}
          </p>
        </div>
        <YearCurve
          dated={dated.filter(({ closes }) => closes >= start)}
          months={monthsFrom(start)}
          now={now}
        />
      </section>
    </>
  )
}

/** Rent Tax Credit if it can be claimed, because so few know of it. Otherwise, what closes first. */
function OpenNow({ schemes, now }: { schemes: ListedScheme[]; now: string }) {
  const rent = schemes.find(({ id }) => id === 'SCH-ROI-RTC')
  const [first] = sortByDates(schemes).dated.filter((item) => isOpenOn(item, now))
  const scheme = rent ?? schemes.find(({ id }) => id === first?.id)
  if (!scheme) return null
  const title = rent
    ? `Claim tax back on ${rent.years[0]} rent`
    : shortNames(schemes).get(scheme.id)
  return (
    <Notched surface="glacier" className={styles.now}>
      <h2 className={styles.label}>Open now</h2>
      <p className={styles.action}>
        <Link to={`/schemes/${scheme.id}`}>{title}</Link>
      </p>
      <p className="muted">{headline(scheme)}</p>
      <span className="corner-bottom" aria-hidden="true">
        <span className="go">
          <Icon sign="arrow" />
        </span>
      </span>
    </Notched>
  )
}
