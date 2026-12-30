import { useId, useState } from 'react'
import { Link } from 'react-router'
import type { ListedScheme } from '../../services/api'
import { today } from '../../words'
import {
  daysBetween,
  firstMonth,
  monthsFrom,
  shortNames,
  sortByDates,
  yearStart,
  type Dated,
} from './calendar'
import styles from './Calendar.module.css'
import { MonthPicker } from './MonthPicker'
import { openWords, YearPlot } from './YearPlot'

type Props = {
  title: string
  schemes: Pick<ListedScheme, 'id' | 'name' | 'windows'>[]
  surface: 'petrol' | 'frost'
  narrow?: boolean // beside something else, with each name above its bar
  className?: string
}

/** When schemes open and close: a line to drag on a wide screen, and twelve months on a phone. */
export function FundingYear({ title, schemes, surface, narrow, className }: Props) {
  const now = today()
  const start = yearStart(now)
  const months = monthsFrom(start)
  const names = shortNames(schemes)
  const named = schemes.map((scheme) => ({ ...scheme, name: names.get(scheme.id) ?? scheme.name }))
  const { dated, undated } = sortByDates(named)
  const thisYear: Dated[] = dated.filter(({ closes }) => closes >= start)
  const heading = useId()

  const [day, setDay] = useState(() => daysBetween(start, now)) // counted from 1 August
  const [month, setMonth] = useState(() => firstMonth(thisYear, months, now.slice(0, 7)))
  if (schemes.length === 0) return null

  return (
    <section
      aria-labelledby={heading}
      className={`panel ${surface} ${styles.year} ${narrow ? styles.narrow : ''} ${className ?? ''}`}
    >
      <div className={styles.head}>
        <h2 id={heading}>{title}</h2>
        {thisYear.length > 0 && (
          <p className={styles.wide}>{openWords(thisYear, start, day, styles.lit)}</p>
        )}
      </div>
      {thisYear.length > 0 && (
        <>
          <YearPlot dated={thisYear} start={start} now={now} day={day} onDay={setDay} />
          <MonthPicker
            dated={thisYear}
            months={months}
            now={now}
            month={month}
            onMonth={setMonth}
          />
        </>
      )}
      {undated.length > 0 && (
        <div className={`${styles.undated} ${thisYear.length === 0 ? styles.only : ''}`}>
          <p className="muted">No fixed date</p>
          <ul role="list">
            {undated
              .toSorted((one, other) => one.name.length - other.name.length)
              .map(({ id, name }) => (
                <li key={id}>
                  <Link to={`/schemes/${id}`} className="pill-link">
                    {name}
                  </Link>
                </li>
              ))}
          </ul>
        </div>
      )}
    </section>
  )
}
