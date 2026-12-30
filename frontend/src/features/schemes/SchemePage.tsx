import { useState } from 'react'
import { Link, useLoaderData } from 'react-router'
import { Outside } from '../../components/Outside'
import { PageHeading } from '../../components/PageHeading'
import { Source } from '../../components/Source'
import { CATEGORIES, JURISDICTIONS } from '../../labels'
import type { SchemeDetail } from '../../services/api'
import { date, deadline, howItWorks, worth } from '../../words'
import { SchemeYear } from './SchemeYear'
import styles from './Schemes.module.css'

/** One scheme in full: who it's for, what it's worth, how to apply and where it all comes from. */
export function SchemePage() {
  const scheme = useLoaderData<SchemeDetail>()
  const [withQuotes, setWithQuotes] = useState(false)
  const { name, versions, relationships, sources } = scheme
  const [newest] = versions

  return (
    <article className={styles.scheme}>
      <p className={styles.back}>
        <Link to="/schemes">All schemes</Link>
      </p>
      <PageHeading title={name} />
      <p>{scheme.description}</p>
      <p className={styles.soft}>
        {scheme.provider}. {CATEGORIES[scheme.category]}, {JURISDICTIONS[scheme.jurisdiction]}.
      </p>
      {!scheme.published && (
        <p className="preview">
          <strong>Preview:</strong> this scheme isn’t published yet.
        </p>
      )}
      <dl className={styles.key}>
        <div>
          <dt>Applications for {newest.year}</dt>
          <dd>{deadline(newest.windows)}</dd>
        </div>
        <div>
          <dt>What it’s worth</dt>
          <dd>{worth(newest.amounts) ?? newest.amounts_note ?? 'No amount is given'}</dd>
          {howItWorks(scheme, newest.amounts).map((words) => (
            <dd key={words} className={styles.note}>
              {words}
            </dd>
          ))}
        </div>
      </dl>
      <p className={styles.links}>
        <Link to="/assessment" className="button">
          Check if it fits you
        </Link>
        <Outside to={scheme.official_url}>Official page</Outside>
      </p>
      <label className={styles.tick}>
        <input
          type="checkbox"
          checked={withQuotes}
          onChange={(event) => setWithQuotes(event.target.checked)}
        />
        Show the official words behind everything
      </label>

      {versions.map((version) => (
        <SchemeYear
          key={version.year}
          version={version}
          basis={scheme.year_basis}
          withQuotes={withQuotes}
        />
      ))}

      {relationships.length > 0 && (
        <section aria-labelledby="with-others" className={styles.year}>
          <h2 id="with-others">With other schemes</h2>
          <ul className={styles.points}>
            {relationships.map((link) => (
              <li key={link.note}>
                {link.note}
                {link.related_scheme_id && (
                  <>
                    {' '}
                    See{' '}
                    <Link to={`/schemes/${link.related_scheme_id}`}>
                      {link.related_scheme_name}
                    </Link>
                    .
                  </>
                )}
                <Source of={link} withQuote={withQuotes} />
              </li>
            ))}
          </ul>
        </section>
      )}

      <section aria-labelledby="sources" className={styles.year}>
        <h2 id="sources">Official sources</h2>
        <ul className={styles.points}>
          {sources.map((source) => (
            <li key={source.id}>
              <Outside to={source.url}>{source.title}</Outside>
              {source.last_checked_on && (
                <span className={styles.note}>Last checked on {date(source.last_checked_on)}</span>
              )}
            </li>
          ))}
        </ul>
      </section>
    </article>
  )
}
