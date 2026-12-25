import { Link } from 'react-router'
import { PageHeading } from '../../components/PageHeading'
import styles from './Assessment.module.css'
import { inWords, type Step } from './steps'

type Props = {
  steps: Step[]
  onChange: (position: number) => void
  onStartAgain: () => void
}

export function ReviewAnswers({ steps, onChange, onStartAgain }: Props) {
  if (steps.length === 0) {
    return (
      <>
        <PageHeading title="There’s nothing to ask yet" />
        <p>No schemes are published yet, so there are no questions to answer.</p>
      </>
    )
  }
  const topics = [...new Set(steps.map(({ question }) => question.topic))]
  return (
    <>
      <PageHeading title="Check your answers" />
      <p>
        That’s every question that could make a difference for you. Your results aren’t ready to
        show yet: they’re the next part of GrantEd being built.
      </p>
      {topics.map((topic) => (
        <section key={topic} className={styles.topic}>
          <h2>{topic}</h2>
          <dl>
            {steps.map((step, position) =>
              step.question.topic === topic ? (
                <div key={step.question.name} className={styles.answered}>
                  <dt>{step.question.question}</dt>
                  <dd>{inWords(step)}</dd>
                  <dd>
                    <button
                      type="button"
                      className={styles.textButton}
                      aria-label={`Change: ${step.question.question}`}
                      onClick={() => onChange(position)}
                    >
                      Change
                    </button>
                  </dd>
                </div>
              ) : null,
            )}
          </dl>
        </section>
      ))}
      <div className={styles.actions}>
        <Link to="/schemes" className="button">
          Browse the schemes
        </Link>
        <button type="button" className={styles.skip} onClick={onStartAgain}>
          Clear my answers and start again
        </button>
      </div>
    </>
  )
}
