import { Link } from 'react-router'
import { Outside } from '../../components/Outside'
import { PageHeading } from '../../components/PageHeading'
import { useProgress } from '../assessment/AssessmentProvider'
import { remaining } from '../assessment/steps'
import { inSections, notMatched } from './groups'
import { ResultCard, type OpenQuestion } from './ResultCard'
import styles from './Results.module.css'
import type { Result } from '../../services/api'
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

  const { results, notice, as_of, money_page, elsewhere } = assessment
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

  const cards = (found: Result[]) =>
    found.map((result) => (
      <ResultCard
        key={`${result.scheme_id} ${result.year} ${result.claimant}`}
        result={result}
        open={describe(result.questions)}
      />
    ))

  return (
    <>
      <PageHeading title={left > 0 ? 'Your results so far' : 'Your results'} />
      <p>{notice} Links to other sites open in a new tab, so your results stay here.</p>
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
        <p className={styles.section}>
          None of the schemes GrantEd checks match your answers. That doesn’t mean there’s nothing
          for you, because GrantEd doesn’t cover everything. Start with your college, below.
        </p>
      )}
      {sections.map(({ section, title, meaning, found }) => (
        <section key={section} aria-labelledby={section} className={styles.section}>
          <h2 id={section}>
            {title} ({found.length})
          </h2>
          <p className={styles.soft}>{meaning}</p>
          {section === 'by_exception' ? (
            <details>
              <summary>See {found.map(({ name }) => name).join(', ')}</summary>
              {cards(found)}
            </details>
          ) : (
            cards(found)
          )}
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
                    What doesn’t fit:{' '}
                    {unmet
                      .flatMap(({ plain_english, note }) =>
                        [plain_english, note?.text ?? []].flat(),
                      )
                      .join(' ')}
                  </span>
                </li>
              ))}
            </ul>
          </details>
        </section>
      )}
      {elsewhere > 0 && (
        <p className={others.length > 0 ? styles.soft : styles.section}>
          We left out {elsewhere} {elsewhere === 1 ? 'scheme that’s' : 'schemes that are'} only for
          students at other colleges.
        </p>
      )}

      <section aria-labelledby="ask" className={`${styles.section} ${styles.ask}`}>
        <h2 id="ask">Stuck? Ask your college</h2>
        <p>
          The access office or student services is the place to ask about money, and about funds
          that aren’t listed here. It’s what they’re there for, so don’t be shy.
        </p>
        {money_page && (
          <p>
            Start here: <Outside to={money_page.url}>{money_page.college}’s page on money</Outside>
          </p>
        )}
      </section>

      <p className={styles.section}>
        Worked out on {date(as_of)}. <Link to="/schemes">See every scheme</Link>
      </p>
    </>
  )
}
