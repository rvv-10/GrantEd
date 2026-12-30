import { useId } from 'react'
import { Link } from 'react-router'
import { Outside } from '../../components/Outside'
import { CATEGORIES } from '../../labels'
import type { Result } from '../../services/api'
import { Reasons } from './Reasons'
import styles from './Results.module.css'
import { amountWords, date, deadline, howItWorks, isClosed, windowWords, worth } from '../../words'

export type OpenQuestion = { name: string; words: string; position: number }

/** One scheme: is it still open, what's it worth, what's left to do, and why it's here. */
export function ResultCard({ result, open }: { result: Result; open: OpenQuestion[] }) {
  const id = useId()
  const { name, provider, category, year, claimant, windows, amounts, checks, met, unmet } = result
  const exceptions = checks.filter(({ kind }) => kind === 'exception')
  const toCheck = checks.filter(({ kind }) => kind !== 'exception')
  const closed = isClosed(result)
  const isOpen = windows.some(({ status }) => status === 'open')

  return (
    <article aria-labelledby={id} className={styles.card}>
      <h3 id={id}>{name}</h3>
      <p className={styles.soft}>
        {provider}. {CATEGORIES[category]}, {year}
        {claimant === 'parent' && ', claimed by your parent'}
      </p>
      <p>{result.description}</p>

      <dl className={styles.key}>
        <div>
          <dt>Applications</dt>
          <dd>
            <strong className={isOpen ? styles.open : undefined}>{deadline(windows)}</strong>
            {result.closes_rule && <span>{result.closes_rule}</span>}
            {closed && result.late_applications && <span>{result.late_applications}</span>}
          </dd>
        </div>
        <div>
          <dt>What it’s worth</dt>
          <dd>
            {amounts.length > 0 ? (
              <strong>{worth(amounts)}</strong>
            ) : (
              <span>{result.amounts_note ?? 'No amount is given.'}</span>
            )}
            {howItWorks(result, amounts).map((words) => (
              <span key={words}>{words}</span>
            ))}
          </dd>
        </div>
      </dl>

      {unmet.length > 0 && (
        <>
          <h4>What doesn’t fit</h4>
          <p className={styles.soft}>The scheme asks for this, and your answers say otherwise.</p>
          <Reasons items={unmet} />
        </>
      )}
      {open.length > 0 && (
        <>
          <h4>Questions that would settle it</h4>
          <ul className={styles.reasons}>
            {open.map(({ name: field, words, position }) => (
              <li key={field}>
                <Link to="/assessment" state={{ position, focusHeading: true }}>
                  {words}
                </Link>
              </li>
            ))}
          </ul>
        </>
      )}
      {toCheck.length > 0 && (
        <>
          <h4>Still to check</h4>
          <Reasons items={toCheck} />
        </>
      )}
      {exceptions.length > 0 && (
        <>
          <h4>{unmet.length > 0 ? 'Exceptions that might apply' : 'Other ways to qualify'}</h4>
          <Reasons items={exceptions} />
        </>
      )}

      {met.length > 0 && (
        <details>
          <summary>
            What fits ({met.length})<span className="visually-hidden">: {name}</span>
          </summary>
          <Reasons items={met} withQuotes />
        </details>
      )}
      <details>
        <summary>
          How to apply, dates and amounts<span className="visually-hidden">: {name}</span>
        </summary>
        <h4>How to apply</h4>
        <p>{result.application_method ?? 'Not given. Check with the provider.'}</p>
        {result.required_documents && (
          <>
            <h4>Documents</h4>
            <p>{result.required_documents}</p>
          </>
        )}
        {windows.length > 0 && (
          <>
            <h4>Dates</h4>
            <ul className={styles.reasons}>
              {windows.map((window) => (
                <li key={window.applies_to}>
                  {window.applies_to}: <strong>{windowWords(window)}</strong>
                </li>
              ))}
            </ul>
          </>
        )}
        {amounts.length > 0 && (
          <>
            <h4>Amounts</h4>
            <ul className={styles.reasons}>
              {amounts.map((amount) => (
                <li key={`${amount.component} ${amount.effective_from}`}>
                  {amount.component}: <strong>{amountWords(amount)}</strong>
                  {amount.benefit_type === 'loan' && ', to pay back'}
                  {amount.calculation_note && (
                    <span className={styles.note}>{amount.calculation_note}</span>
                  )}
                </li>
              ))}
            </ul>
          </>
        )}
      </details>

      <p className={styles.links}>
        <Link to={`/schemes/${result.scheme_id}`}>
          Full details <span className="visually-hidden">of {name}</span>
        </Link>
        <Outside to={result.application_url}>
          Where to apply <span className="visually-hidden">for {name}</span>
        </Outside>
        {result.official_url !== result.application_url && (
          <Outside to={result.official_url}>
            Official page <span className="visually-hidden">for {name}</span>
          </Outside>
        )}
      </p>
      <p className={styles.soft}>
        An AI assistant (Claude) checked this against the official pages on{' '}
        {date(result.verified_on)}.
      </p>
    </article>
  )
}
