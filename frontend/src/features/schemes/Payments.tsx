import { Icon } from '../../components/Icon'
import type { Amount, SchemeDetail, Version } from '../../services/api'
import { amountWords, capital, howItWorks, money } from '../../words'
import styles from './Scheme.module.css'

/** Every recorded amount, with a bar to compare them. */
export function Payments({ scheme, version }: { scheme: SchemeDetail; version: Version }) {
  const { amounts, amounts_note } = version
  const byDistance = distances(amounts)
  return (
    <>
      {amounts.length === 0 && <p>{amounts_note ?? 'No amount is given.'}</p>}
      {byDistance ? <ByDistance rows={byDistance} /> : <Bars amounts={amounts} />}
      {howItWorks(scheme, amounts).map((words) => (
        <p key={words} className="muted">
          {words}
        </p>
      ))}
    </>
  )
}

function Bars({ amounts }: { amounts: Amount[] }) {
  const most = Math.max(...amounts.map(({ amount }) => Number(amount)))
  const kinds = new Set(amounts.map(({ benefit_type }) => benefit_type))
  return (
    <ul role="list" className={styles.amounts}>
      {amounts.map((item) => (
        <li key={`${item.component} ${item.effective_from}`}>
          <span>
            {capital(item.component)}
            {item.benefit_type === 'loan' && kinds.size > 1 && ', to pay back'}
          </span>
          <b>{amountWords(item)}</b>
          {amounts.length > 1 && (
            <i aria-hidden="true">
              <i style={{ width: `${(Number(item.amount) / most) * 100}%` }} />
            </i>
          )}
          {item.calculation_note && <small>{item.calculation_note}</small>}
        </li>
      ))}
    </ul>
  )
}

type Row = { rate: string; near: Amount; far: Amount }

/** SUSI pays each rate by how far home is from college. A table shows that better than ten bars. */
function distances(amounts: Amount[]): Row[] | null {
  const rows = new Map<string, Partial<Row>>()
  for (const amount of amounts) {
    const found = /^(.+), home (30 km or more|under 30 km) from college$/.exec(amount.component)
    if (!found) return null
    const row = { ...rows.get(found[1]), [found[2] === 'under 30 km' ? 'near' : 'far']: amount }
    rows.set(found[1], row)
  }
  const whole = [...rows].flatMap(([rate, { near, far }]) =>
    near && far ? [{ rate, near, far }] : [],
  )
  return whole.length > 0 && whole.length * 2 === amounts.length ? whole : null
}

function ByDistance({ rows }: { rows: Row[] }) {
  return (
    <>
      <table className={styles.distances}>
        <caption className="visually-hidden">A year, by how far home is from college</caption>
        <thead>
          <tr>
            <th scope="col">
              <span className="visually-hidden">Rate</span>
            </th>
            <th scope="col">
              Under 30 km <span className="visually-hidden">from college</span>
            </th>
            <th scope="col">
              30 km or more <span className="visually-hidden">from college</span>
            </th>
          </tr>
        </thead>
        <tbody>
          {rows.map(({ rate, near, far }) => (
            <tr key={rate}>
              <th scope="row">{rate}</th>
              <td>{money(near.amount, near.currency)}</td>
              <td>{money(far.amount, far.currency)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="muted">A year, by distance from home to college.</p>
      <details className="fold">
        <summary>
          What each rate needs <Icon sign="down" size={22} />
        </summary>
        <dl>
          {rows.flatMap(({ near, far }) =>
            [near, far].map(({ component, calculation_note }) => (
              <div key={component}>
                <dt>{component}</dt>
                <dd>{calculation_note}</dd>
              </div>
            )),
          )}
        </dl>
      </details>
    </>
  )
}
