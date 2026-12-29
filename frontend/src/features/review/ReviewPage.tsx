import type { ReactNode } from 'react'
import { useLoaderData } from 'react-router'
import { PageHeading } from '../../components/PageHeading'
import type { PageChange, RecordStatus, Review } from '../../services/api'
import { date } from '../../words'
import styles from './Review.module.css'

const VERIFICATION: Record<RecordStatus['verification_status'], string> = {
  researching: 'Being researched',
  awaiting_verification: 'Waiting to be verified',
  verified: 'Verified',
}

const PUBLICATION: Record<RecordStatus['publication_status'], string> = {
  unpublished: 'Not published',
  published: 'Published',
  archived: 'Archived',
}

const CHANGES: Record<PageChange['change'], string> = {
  none_to_facts: 'No fact changed',
  facts_changed: 'A fact changed',
  under_review: 'Not decided yet',
}

/**
 * The admin page. Nothing links here, and Caddy asks for a password. It only shows: a decision is
 * made in `research/`, through a pull request (ADR 0002).
 */
export function ReviewPage() {
  const { records, changes } = useLoaderData<Review>()
  const waiting = records.filter((record) => record.needs_attention)

  return (
    <>
      <PageHeading title="Research review" />
      <p>
        Every record, published or not. To change one, edit <code>research/</code> and open a pull
        request.
      </p>

      <section className={styles.section}>
        <h2>Needs attention</h2>
        {waiting.length === 0 ? (
          <p>Nothing. Every record is verified, and no page it cites is under review.</p>
        ) : (
          <ul>
            {waiting.map((record) => (
              <li key={record.scheme_id + record.year}>
                <strong>
                  {record.name}, {record.year}:
                </strong>{' '}
                {reasons(record)}
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className={styles.section}>
        <h2 id="records">All records</h2>
        <Scrolls labelledBy="records">
          <thead>
            <tr>
              <th scope="col">Scheme</th>
              <th scope="col">Year</th>
              <th scope="col">Research</th>
              <th scope="col">Students see it</th>
              <th scope="col">Pages cited</th>
              <th scope="col">All read since</th>
            </tr>
          </thead>
          <tbody>
            {records.map((record) => (
              <tr key={record.scheme_id + record.year}>
                <th scope="row">
                  {record.name}
                  <span className={styles.soft}>{record.provider}</span>
                </th>
                <td>{record.year}</td>
                <td>
                  {VERIFICATION[record.verification_status]}
                  {record.verified_on && (
                    <span className={styles.soft}>
                      {date(record.verified_on)}, by{' '}
                      {record.verified_by === 'claude' ? 'Claude' : 'the owner'}
                    </span>
                  )}
                </td>
                <td>
                  {PUBLICATION[record.publication_status]}
                  {record.published_on && (
                    <span className={styles.soft}>{date(record.published_on)}</span>
                  )}
                </td>
                <td>{record.sources}</td>
                <td>{record.oldest_check ? date(record.oldest_check) : 'Not read yet'}</td>
              </tr>
            ))}
          </tbody>
        </Scrolls>
      </section>

      <section className={styles.section}>
        <h2 id="changes">Official pages that changed</h2>
        {changes.length === 0 ? (
          <p>None so far.</p>
        ) : (
          <Scrolls labelledBy="changes">
            <thead>
              <tr>
                <th scope="col">Page</th>
                <th scope="col">Read on</th>
                <th scope="col">Before that</th>
                <th scope="col">What it means</th>
                <th scope="col">Schemes that cite it</th>
              </tr>
            </thead>
            <tbody>
              {changes.map((change) => (
                <tr key={change.source_id + change.checked_on}>
                  <th scope="row">
                    <a href={change.url}>{change.title}</a>
                    <span className={styles.soft}>{change.source_id}</span>
                  </th>
                  <td>{date(change.checked_on)}</td>
                  <td>{change.checked_before ? date(change.checked_before) : 'Not read before'}</td>
                  <td>{CHANGES[change.change]}</td>
                  <td>{change.schemes.join(', ') || 'None'}</td>
                </tr>
              ))}
            </tbody>
          </Scrolls>
        )}
      </section>
    </>
  )
}

function reasons({ verification_status, under_review }: RecordStatus): string {
  const status = verification_status === 'verified' ? [] : [VERIFICATION[verification_status]]
  return [...status, ...under_review.map((page) => `${page} is under review`)].join('. ') + '.'
}

/** A wide table scrolls by itself on a phone. */
function Scrolls({ labelledBy, children }: { labelledBy: string; children: ReactNode }) {
  return (
    // oxlint-disable-next-line jsx-a11y/no-noninteractive-tabindex -- so the arrow keys can scroll it
    <section className={styles.scrolls} aria-labelledby={labelledBy} tabIndex={0}>
      <table aria-labelledby={labelledBy}>{children}</table>
    </section>
  )
}
