import { useLoaderData } from 'react-router'
import { PageHeading } from '../components/PageHeading'
import { CATEGORIES, JURISDICTIONS } from '../labels'
import type { SchemeSummary } from '../services/api'
import styles from './SchemesPage.module.css'

export function SchemesPage() {
  const schemes = useLoaderData<SchemeSummary[]>()
  const isPreview = schemes.some((scheme) => !scheme.published)

  return (
    <>
      <PageHeading title="Schemes" />
      {schemes.length === 0 ? (
        <p>No schemes are published yet. Please check back soon.</p>
      ) : (
        <p>
          {schemes.length === 1 ? '1 scheme' : `${schemes.length} schemes`}, in alphabetical order.
        </p>
      )}
      {isPreview && (
        <p className={styles.preview}>
          <strong>Preview:</strong> some of these schemes aren’t published yet.
        </p>
      )}
      <ul className={styles.list}>
        {schemes.map((scheme) => (
          <li key={scheme.id}>
            <h2>{scheme.name}</h2>
            <p className={styles.provider}>{scheme.provider}</p>
            <p className={styles.description}>{scheme.description}</p>
            <p className={styles.facts}>
              {CATEGORIES[scheme.category]}, {JURISDICTIONS[scheme.jurisdiction]}
            </p>
          </li>
        ))}
      </ul>
    </>
  )
}
