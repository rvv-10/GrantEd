import type { ReactNode } from 'react'
import { Link } from 'react-router'
import { count, monthName, shortDate } from '../../words'
import { addDays, daysBetween, daysIn, isOpenOn, monthsFrom, type Dated } from './calendar'
import styles from './Calendar.module.css'

type Props = {
  dated: Dated[]
  start: string
  now: string
  day: number
  onDay: (day: number) => void
}

/** "On 30 December, three open". */
export function openWords(dated: Dated[], start: string, day: number, lit?: string): ReactNode {
  const date = addDays(start, day)
  const open = dated.filter((item) => isOpenOn(item, date)).length
  return (
    <>
      On {shortDate(date, start)},{' '}
      <b className={open > 0 ? lit : undefined}>
        {open > 0 ? count(open) : 'no dated scheme'} open
      </b>
    </>
  )
}

/**
 * One bar for each scheme, and a line to move through the year. The line, its label and the slider
 * under it are all placed from the same two numbers, so they can't drift apart.
 */
export function YearPlot({ dated, start, now, day, onDay }: Props) {
  const days = daysIn(start)
  const date = addDays(start, day)
  const share = (some: number) => `${(Math.max(0, Math.min(days, some)) / days) * 100}%`
  const open = dated.filter((item) => isOpenOn(item, date)).length
  const label = date === now ? 'Today' : shortDate(date, start)

  return (
    <div className={styles.wide}>
      <div className={styles.plot}>
        <div className={styles.months} aria-hidden="true">
          {monthsFrom(start).map((month) => (
            <span key={month}>{monthName(month, 'short')}</span>
          ))}
        </div>
        <ul role="list">
          {dated.map((item) => {
            const from = item.opens ? daysBetween(start, item.opens) : 0
            const to = daysBetween(start, item.closes)
            const isLit = isOpenOn(item, date)
            return (
              <li key={item.id} className={`${styles.lane} ${isLit ? styles.on : ''}`}>
                <Link to={`/schemes/${item.id}`}>
                  {item.name}
                  <span className="visually-hidden">
                    , {item.opens && `opens ${shortDate(item.opens, now)}, `}
                    closes {shortDate(item.closes, now)}
                  </span>
                </Link>
                <span
                  className={item.opens ? styles.bar : `${styles.bar} ${styles.unknownStart}`}
                  style={{ left: share(from), right: `calc(100% - ${share(to)})` }}
                />
              </li>
            )
          })}
        </ul>
        <div className={styles.line} aria-hidden="true">
          <span className={styles.beam} style={{ left: share(day + 0.5) }} />
          <b style={{ '--at': share(day + 0.5) }}>{label}</b>
        </div>
      </div>
      <label className={styles.slider}>
        <span className="visually-hidden">Move through the year</span>
        <input
          type="range"
          min={0}
          max={days - 1}
          value={day}
          aria-valuetext={`${label}, ${open > 0 ? count(open) : 'no dated scheme'} open`}
          onChange={(event) => onDay(Number(event.target.value))}
        />
      </label>
    </div>
  )
}
