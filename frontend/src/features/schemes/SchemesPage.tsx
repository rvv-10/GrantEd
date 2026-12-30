import { useLoaderData, useLocation, useSearchParams } from 'react-router'
import { Coverage } from '../../components/Coverage'
import { PageHeading } from '../../components/PageHeading'
import { Photo } from '../../components/Photo'
import { kindFrom, KINDS, type Kind } from '../../kinds'
import type { ListedScheme } from '../../services/api'
import { today, type State } from '../../words'
import { applyFilters, NO_FILTERS, place, type Placed } from './filters'
import { useFilters } from './FiltersProvider'
import { useSaved } from './SavedProvider'
import { SchemeCard, SchemeLines } from './SchemeCard'
import { SchemeFilters } from './SchemeFilters'
import styles from './Schemes.module.css'

/** Every scheme. The filters work here, because the whole list is small. */
export function SchemesPage() {
  const schemes = useLoaderData<ListedScheme[]>()
  const [filters, setFilters] = useFilters()
  const [address, setAddress] = useSearchParams()
  const { saved } = useSaved()

  const kind = kindFrom(address.get('type'))
  const setKind = (chosen: Kind | null) =>
    setAddress(chosen ? { type: KINDS[chosen].slug } : {}, { preventScrollReset: true })
  const shown = applyFilters(place(schemes, today()), filters, kind, saved)
  const total = schemes.length === 1 ? '1 scheme' : `${schemes.length} schemes`

  function clear() {
    setFilters(NO_FILTERS)
    setKind(null)
  }

  if (schemes.length === 0) {
    return (
      <section className={`panel petrol ${styles.top}`}>
        <PageHeading title="Schemes" />
        <p>No schemes are published yet. Please check back soon.</p>
      </section>
    )
  }
  return (
    <>
      <section className={`panel petrol ${styles.top}`}>
        <Photo name="campus-dark" className={styles.photo} first />
        <PageHeading title="All schemes">All {total}</PageHeading>
      </section>
      {schemes.some(({ published }) => !published) && (
        <p className="preview">
          <strong>Preview:</strong> some of these schemes aren’t published yet.
        </p>
      )}
      <SchemeFilters schemes={schemes} kind={kind} onKind={setKind} />
      {/* A screen reader reads this out when it changes, but only once the current word is done. */}
      <p aria-live="polite" className="visually-hidden">
        Showing {shown.length} of {total}.
      </p>
      {shown.length === 0 ? (
        <div className={`panel pane ${styles.none}`}>
          <p>
            {filters.onlySaved && saved.size === 0
              ? 'Nothing saved yet. What you save lasts until you close this tab.'
              : 'No scheme matches. Try another word, or fewer filters. Your college may know more.'}
          </p>
          <button type="button" className="button" onClick={clear}>
            Clear filters
          </button>
        </div>
      ) : filters.sort === 'soonest' ? (
        <ByState placed={shown} />
      ) : (
        <Cards of={shown} title="In order" isTitleHidden />
      )}
      <section aria-labelledby="coverage">
        <h2 id="coverage" className={styles.group}>
          What’s in this list so far
        </h2>
        <div className={`panel pane ${styles.coverage}`}>
          <Coverage />
        </div>
      </section>
    </>
  )
}

/** What a student can act on comes first. What has closed is one line each. */
function ByState({ placed }: { placed: Placed[] }) {
  const { search } = useLocation()
  const those = (state: State) => placed.filter(({ standing }) => standing.state === state)
  const [now, unsure, soon, closed] = (['now', 'unsure', 'soon', 'closed'] as const).map(those)
  return (
    <>
      {now.length > 0 && <Cards of={now} title="Available now" />}
      {unsure.length > 0 && <Cards of={unsure} title="Ask for the dates" />}
      {soon.length + closed.length > 0 && (
        <div className={styles.later}>
          {soon.length > 0 && <Cards of={soon} title="Opening soon" />}
          {closed.length > 0 && (
            <section>
              <h2 className={styles.group}>Closed this year</h2>
              <div className={`panel pane ${styles.closed}`}>
                <SchemeLines items={closed} from={search} />
                {closed.some(({ scheme }) => scheme.id.startsWith('SCH-ROI-SUSI')) && (
                  <p className="muted">SUSI still takes some late applications.</p>
                )}
              </div>
            </section>
          )}
        </div>
      )}
    </>
  )
}

type CardsProps = { of: Placed[]; title: string; isTitleHidden?: boolean }

function Cards({ of: placed, title, isTitleHidden }: CardsProps) {
  const { search } = useLocation()
  return (
    <section className={isTitleHidden ? styles.untitled : undefined}>
      <h2 className={isTitleHidden ? 'visually-hidden' : styles.group}>{title}</h2>
      {/* The role looks unneeded, but Safari ignores a list that has no bullets. */}
      <ul role="list" className={styles.cards}>
        {placed.map(({ scheme, standing }) => (
          <SchemeCard key={scheme.id} scheme={scheme} standing={standing} from={search} />
        ))}
      </ul>
    </section>
  )
}
