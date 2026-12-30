import { monthName } from '../../words'
import { isOpenIn, type Dated } from './calendar'
import styles from './Calendar.module.css'

const WIDTH = 480
const HEIGHT = 112

/** How many schemes with dates are open in each month, as one line. */
export function YearCurve({
  dated,
  months,
  now,
}: {
  dated: Dated[]
  months: string[]
  now: string
}) {
  const numbers = months.map((month) => dated.filter((item) => isOpenIn(item, month)).length)
  const most = Math.max(...numbers, 1)
  const x = (i: number) => (i * WIDTH) / (months.length - 1)
  const y = (number: number) => HEIGHT - 6 - (number / most) * (HEIGHT - 26)
  const line = numbers
    .map((number, i) => {
      if (i === 0) return `M0 ${y(number)}`
      const middle = (x(i - 1) + x(i)) / 2
      return `C${middle} ${y(numbers[i - 1])} ${middle} ${y(number)} ${x(i)} ${y(number)}`
    })
    .join('')
  const at = months.indexOf(now.slice(0, 7))
  const across = (i: number) => `${(i / (months.length - 1)) * 100}%`

  return (
    <figure className={styles.curve}>
      <figcaption className="visually-hidden">
        Schemes with dates that are open each month:{' '}
        {months.map((month, i) => `${monthName(month)} ${numbers[i]}`).join(', ')}.
      </figcaption>
      <div>
        <svg aria-hidden="true" viewBox={`0 0 ${WIDTH} ${HEIGHT}`} preserveAspectRatio="none">
          <defs>
            <linearGradient id="curve-fill" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#5fa9ba" stopOpacity=".45" />
              <stop offset="1" stopColor="#5fa9ba" stopOpacity="0" />
            </linearGradient>
            <linearGradient id="curve-line" x1="0" x2="1">
              <stop offset="0" stopColor="#9ccbd6" />
              <stop offset=".36" stopColor="#0b4352" />
              <stop offset=".62" stopColor="#1f6a7c" />
              <stop offset="1" stopColor="#9ccbd6" />
            </linearGradient>
          </defs>
          <path d={`${line}V${HEIGHT}H0Z`} fill="url(#curve-fill)" />
          <path d={line} fill="none" stroke="url(#curve-line)" />
        </svg>
        <span style={{ left: across(at), top: `${(y(numbers[at]) / HEIGHT) * 100}%` }} />
      </div>
      <p aria-hidden="true">
        {months.map((month, i) =>
          i % 2 === 0 && i > 0 ? (
            <span key={month} style={{ left: across(i) }} className={i === at ? styles.now : ''}>
              {monthName(month, 'short')}
            </span>
          ) : null,
        )}
      </p>
    </figure>
  )
}
