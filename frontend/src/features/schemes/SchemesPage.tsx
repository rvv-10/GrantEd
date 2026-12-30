import { useLoaderData, useSearchParams } from 'react-router'
import { Coverage } from '../../components/Coverage'
import { PageHeading } from '../../components/PageHeading'
import { Photo } from '../../components/Photo'
import { kindFrom, KINDS } from '../../kinds'
import type { ListedScheme } from '../../services/api'
import { today } from '../../words'
import { applyFilters, NO_FILTERS, place, type Filters } from './filters'
import { useFilters } from './FiltersProvider'
import { useSaved } from './SavedProvider'
import { SchemeFilters } from './SchemeFilters'
import { SchemeGroups } from './SchemeGroups'
import styles from './Schemes.module.css'

/** Every scheme. The filters work here, because the whole list is small. */
export function SchemesPage() {
  const schemes = useLoaderData<ListedScheme[]>()
  const [kept, keep] = useFilters('schemes')
  const [address, setAddress] = useSearchParams()
  const { saved } = useSaved()

  // The type is in the address, so a list can be shared. It says nothing about the student.
  const filters: Filters = { ...kept, kind: kindFrom(address.get('type')) }
  const shown = applyFilters(place(schemes, today()), filters, saved)
  const total = schemes.length === 1 ? '1 scheme' : `${schemes.length} schemes`

  function change(changed: Filters) {
    keep(changed)
    if (changed.kind === filters.kind) return
    const type = changed.kind && KINDS[changed.kind].slug
    setAddress(type ? { type } : {}, { preventScrollReset: true })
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
      <SchemeFilters schemes={schemes} filters={filters} onChange={change} />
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
          <button type="button" className="button" onClick={() => change(NO_FILTERS)}>
            Clear filters
          </button>
        </div>
      ) : (
        <SchemeGroups placed={shown} isInOrder={filters.sort !== 'soonest'} />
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
