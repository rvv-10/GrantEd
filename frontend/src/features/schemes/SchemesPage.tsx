import { Link, useLoaderData } from 'react-router'
import { Coverage } from '../../components/Coverage'
import { PageHeading } from '../../components/PageHeading'
import { CATEGORIES, JURISDICTIONS } from '../../labels'
import type { ListedScheme } from '../../services/api'
import { deadline } from '../../words'
import { applyFilters } from './filters'
import { useFilters } from './FiltersProvider'
import { SchemeFilters } from './SchemeFilters'
import styles from './Schemes.module.css'

/** Every scheme, in the API's order. The filters work here, because the whole list is small. */
export function SchemesPage() {
  const schemes = useLoaderData<ListedScheme[]>()
  const [filters] = useFilters()
  const shown = applyFilters(schemes, filters)
  const total = schemes.length === 1 ? '1 scheme' : `${schemes.length} schemes`

  if (schemes.length === 0) {
    return (
      <>
        <PageHeading title="Schemes" />
        <p>No schemes are published yet. Please check back soon.</p>
      </>
    )
  }
  return (
    <>
      <PageHeading title="Schemes" />
      {schemes.some(({ published }) => !published) && (
        <p className="preview">
          <strong>Preview:</strong> some of these schemes aren’t published yet.
        </p>
      )}
      <SchemeFilters schemes={schemes} />
      {/* A screen reader reads this out when it changes, but only once the current word is done. */}
      <p aria-live="polite" className={styles.count}>
        {shown.length === schemes.length
          ? `${total}, in alphabetical order.`
          : `Showing ${shown.length} of ${total}.`}
        {shown.length === 0 && ' Try another word, or fewer filters. Your college may know more.'}
      </p>
      {/* The role looks unneeded, but Safari ignores a list that has no bullets. */}
      <ul role="list" className={styles.list}>
        {shown.map((scheme) => (
          <li key={scheme.id}>
            <h2>
              <Link to={`/schemes/${scheme.id}`}>{scheme.name}</Link>
            </h2>
            <p className={styles.soft}>{scheme.provider}</p>
            <p className={styles.description}>{scheme.description}</p>
            <p className={styles.facts}>
              {CATEGORIES[scheme.category]}, {JURISDICTIONS[scheme.jurisdiction]}.{' '}
              {deadline(scheme.windows)}.
            </p>
          </li>
        ))}
      </ul>
      <section aria-labelledby="coverage" className={styles.year}>
        <h2 id="coverage">What’s in this list so far</h2>
        <Coverage />
      </section>
    </>
  )
}
