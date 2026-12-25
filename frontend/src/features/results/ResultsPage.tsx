import { Link } from 'react-router'
import { PageHeading } from '../../components/PageHeading'
import type { Result } from '../../services/api'
import { useProgress } from '../assessment/AssessmentProvider'
import { remaining } from '../assessment/steps'
import { SHOWN_GROUPS } from './groups'
import styles from './Results.module.css'

/** What the API made of the answers. Like the answers, it's only in this tab's memory. */
export function ResultsPage() {
  const [{ steps, questions, results: assessment }] = useProgress()
  if (!assessment) {
    return (
      <>
        <PageHeading title="No results to show yet" />
        <p>
          Your results are worked out from your answers. GrantEd doesn’t store either, so reloading
          the page or changing an answer clears them.
        </p>
        <Link to="/assessment" className="button">
          {steps.length > 0 ? 'Go back to your answers' : 'Start your assessment'}
        </Link>
      </>
    )
  }

  const { results, notice } = assessment
  const left = remaining(steps, questions ?? []).length
  // A scheme can have one result for the student and another for a parent. Either can match.
  const all = new Set(results.map(({ scheme_id }) => scheme_id))
  const matched = new Set(
    results.filter(({ group }) => group !== 'not_matched').map(({ scheme_id }) => scheme_id),
  )
  const notMatched = all.size - matched.size

  return (
    <>
      <PageHeading title={left > 0 ? 'Your results so far' : 'Your results'} />
      <p>{notice}</p>
      {results.some(({ published }) => !published) && (
        <p className="preview">
          <strong>Preview:</strong> some of these schemes aren’t published yet.
        </p>
      )}
      {left > 0 && (
        <p className={styles.more}>
          You have up to {left} {left === 1 ? 'question' : 'questions'} left, and the answers could
          change these results.
        </p>
      )}
      <Link to="/assessment" className="button">
        {left > 0 ? 'Answer more questions' : 'Check or change your answers'}
      </Link>

      {SHOWN_GROUPS.map(({ group, title, meaning }) => {
        const found = results.filter((result) => result.group === group)
        if (found.length === 0) return null
        return (
          <section key={group} aria-labelledby={group} className={styles.group}>
            <h2 id={group}>
              {title} ({found.length})
            </h2>
            <p className={styles.meaning}>{meaning}</p>
            <ul>
              {found.map((result) => (
                <li key={`${result.scheme_id} ${result.year} ${result.claimant}`}>
                  <ResultSummary result={result} />
                </li>
              ))}
            </ul>
          </section>
        )
      })}
      {notMatched > 0 && (
        <p className={styles.group}>
          {matched.size === 0
            ? 'None of the schemes GrantEd checks match your answers.'
            : notMatched === 1
              ? '1 other scheme doesn’t match your answers.'
              : `${notMatched} other schemes don’t match your answers.`}{' '}
          <Link to="/schemes">See every scheme</Link>
        </p>
      )}
    </>
  )
}

function ResultSummary({ result }: { result: Result }) {
  const { name, year, claimant, needs_exception, questions, official_url } = result
  return (
    <>
      <h3>{name}</h3>
      <p className={styles.facts}>
        {year}
        {claimant === 'parent' && ', claimed by your parent'}
      </p>
      {needs_exception && <p>Only possible if one of the scheme’s exceptions applies to you.</p>}
      {questions.length > 0 && (
        <p>
          {questions.length === 1 ? '1 question' : `${questions.length} questions`} you haven’t
          answered could settle this.
        </p>
      )}
      <a href={official_url}>
        Official page <span className="visually-hidden">for {name}</span>
      </a>
    </>
  )
}
