import type { ReactNode } from 'react'
import { Link, useLocation } from 'react-router'
import { Icon, KindIcon } from '../../components/Icon'
import { Notched } from '../../components/Notched'
import { kindOf, KINDS } from '../../kinds'
import type { ListedScheme } from '../../services/api'
import { headline, smallPrint, type Standing, type State } from '../../words'
import { SaveButton } from './SavedProvider'
import styles from './SchemeCard.module.css'

/** What a card needs, whether it comes from the list or from the results. */
export type CardScheme = Pick<ListedScheme, 'id' | 'name' | 'category' | 'benefit_type' | 'amounts'>
type Props = { scheme: CardScheme; standing: Standing; children?: ReactNode }

/** A link that remembers the page it's on, so the scheme's page can lead back to it. */
export function SchemeLink({ scheme: { id, name } }: { scheme: Pick<CardScheme, 'id' | 'name'> }) {
  const { pathname, search } = useLocation()
  return (
    <Link to={`/schemes/${id}`} state={{ from: pathname + search }}>
      {name}
    </Link>
  )
}

/** One scheme as a panel. */
export function SchemeCard({ scheme, standing, children }: Props) {
  const { state, first, second } = standing
  const kind = kindOf(scheme)
  const surface = state === 'soon' ? 'petrol' : state === 'closed' ? 'pane' : 'frost'
  return (
    <Notched as="li" surface={surface} className={styles.card}>
      <p className={styles.kind}>
        <KindIcon kind={kind} />
        {KINDS[kind].one}
      </p>
      <SaveButton scheme={scheme} />
      <p className={styles.amount}>{headline(scheme)}</p>
      <p className={styles.print}>{smallPrint(scheme)}</p>
      <h3>
        <SchemeLink scheme={scheme} />
      </h3>
      {children}
      <p className={styles.standing}>
        <StateSign state={state} />
        <span>
          {first}
          {second && <small>{second}</small>}
        </span>
      </p>
      <span className="corner-bottom" aria-hidden="true">
        <span className="go">
          <Icon sign="arrow" />
        </span>
      </span>
    </Notched>
  )
}

/** The same schemes in short, for the ones that have closed. */
export function SchemeLines({ items }: { items: { scheme: CardScheme; standing: Standing }[] }) {
  return (
    <ul role="list" className={styles.lines}>
      {items.map(({ scheme, standing }) => (
        <li key={scheme.id}>
          <KindIcon kind={kindOf(scheme)} />
          <h3>
            <SchemeLink scheme={scheme} />
          </h3>
          <p>{headline(scheme)}</p>
          <p className={styles.date}>
            <StateSign state={standing.state} />
            {standing.first}
          </p>
          <SaveButton scheme={scheme} />
        </li>
      ))}
    </ul>
  )
}

/** Full, half or crossed out. The words beside it say the same. */
export function StateSign({ state }: { state: State }) {
  return (
    <svg className={styles.sign} data-state={state} viewBox="0 0 16 16" aria-hidden="true">
      <circle cx="8" cy="8" r="6" />
      {state === 'soon' && <path data-full d="M8 2a6 6 0 0 1 0 12z" />}
      {state === 'closed' && <path d="M4 12l8-8" />}
    </svg>
  )
}
