import type { Window } from '../../services/api'
import { mainWindow, monthName, shortDate } from '../../words'
import { isOpenIn, monthsFrom, yearStart } from '../calendar/calendar'
import styles from './Scheme.module.css'

/** The funding year in twelve blocks, with the open months filled in. */
export function DateRibbon({ windows, now }: { windows: Window[]; now: string }) {
  const window = mainWindow(windows)
  const months = monthsFrom(yearStart(now))
  if (!window?.closes_on) return null
  const { opens_on: opens, closes_on: closes } = window
  const isOn = (month: string) => isOpenIn({ id: '', name: '', opens, closes }, month)
  if (!months.some(isOn)) return null

  const from = opens ? `Open from ${shortDate(opens, now)} to` : 'Closing date'
  return (
    <div>
      <p className="visually-hidden">
        {from} {shortDate(closes, now)}. Today is {shortDate(now, now)}.
      </p>
      <div aria-hidden="true" className={styles.ribbon}>
        {months.map((month) => (
          <i key={month} data-on={isOn(month)} data-now={now.startsWith(month)}>
            <span>{monthName(month).charAt(0)}</span>
          </i>
        ))}
      </div>
    </div>
  )
}
