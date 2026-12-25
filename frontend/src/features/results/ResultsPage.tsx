import { Link } from 'react-router'
import { PageHeading } from '../../components/PageHeading'
import { useProgress } from '../assessment/AssessmentProvider'
import { remaining } from '../assessment/steps'
import { inSections, notMatched } from './groups'
import { ResultCard, type OpenQuestion } from './ResultCard'
import styles from './Results.module.css'
import { date } from '../../words'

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

  const { results, notice, as_of } = assessment
  const left = remaining(steps, questions ?? []).length
  const sections = inSections(results)
  const others = notMatched(results)

  /** The API names a question by its field. Its words, and where to answer it, are already here. */
  function describe(names: string[]): OpenQuestion[] {
    return (questions ?? [])
      .filter(({ name }) => names.includes(name))
      .map(({ name, question }) => {
        const skipped = steps.findIndex((step) => step.question.name === name)
        return { name, words: question, position: skipped === -1 ? steps.length : skipped }
      })
  }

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

      {sections.length === 0 && (
        <p className={styles.section}>None of the schemes GrantEd checks match your answers.</p>
      )}
      {sections.map(({ section, title, meaning, found }) => (
        <section key={section} aria-labelledby={section} className={styles.section}>
          <h2 id={section}>
            {title} ({found.length})
          </h2>
          <p className={styles.soft}>{meaning}</p>
          {found.map((result) => (
            <ResultCard
              key={`${result.scheme_id} ${result.year} ${result.claimant}`}
              result={result}
              open={describe(result.questions)}
            />
          ))}
        </section>
      ))}

      {others.length > 0 && (
        <section aria-labelledby="others" className={styles.section}>
          <h2 id="others">Didn’t match</h2>
          <details>
            <summary>
              See why {others.length === 1 ? 'this one' : `these ${others.length}`} didn’t match
            </summary>
            <ul className={styles.reasons}>
              {others.map(({ scheme_id, year, claimant, name, unmet }) => (
                <li key={`${scheme_id} ${year} ${claimant}`}>
                  <Link to={`/schemes/${scheme_id}`}>{name}</Link>
                  {claimant === 'parent' && ', claimed by your parent'}
                  <span className={styles.note}>
                    What doesn’t fit: {unmet.map((reason) => reason.plain_english).join(' ')}
                  </span>
                </li>
              ))}
            </ul>
          </details>
        </section>
      )}
      <p className={styles.section}>
        Worked out on {date(as_of)}. <Link to="/schemes">See every scheme</Link>
      </p>
    </>
  )
}
