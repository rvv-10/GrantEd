import { Icon } from '../../components/Icon'
import { PageHeading } from '../../components/PageHeading'
import styles from './Assessment.module.css'
import { Privacy } from './QuestionForm'
import { inWords, type Step } from './steps'
import { useSend, type Work } from './useSend'

type Props = {
  steps: Step[]
  onResults: Work
  onChange: (position: number) => void
  onStartAgain: () => void
}

export function ReviewAnswers({ steps, onResults, onChange, onStartAgain }: Props) {
  const { isSending, send, status } = useSend()
  if (steps.length === 0) {
    return (
      <>
        <PageHeading title="There’s nothing to ask yet" />
        <p className={styles.hint}>
          No schemes are published yet, so there are no questions to answer.
        </p>
      </>
    )
  }
  const topics = [...new Set(steps.map(({ question }) => question.topic))]
  return (
    <>
      <PageHeading title="Check your answers" />
      <p className={styles.hint}>
        That’s every question that could make a difference for you. Change anything that isn’t
        right, then see your results.
      </p>
      <div className={styles.actions}>
        <button
          type="button"
          className="button large"
          aria-disabled={isSending}
          onClick={() => void send(onResults)}
        >
          See my results <Icon sign="arrow" />
        </button>
        <button type="button" className={styles.textButton} onClick={onStartAgain}>
          Clear my answers and start again
        </button>
      </div>
      {status}
      {topics.map((topic) => (
        <section key={topic} className={styles.answers}>
          <h2>{topic}</h2>
          <dl>
            {steps.map((step, position) =>
              step.question.topic === topic ? (
                <div key={step.question.name}>
                  <dt>{step.question.question}</dt>
                  <dd>{inWords(step)}</dd>
                  <dd>
                    <button
                      type="button"
                      className="pill-link"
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
      <div className={styles.foot}>
        <Privacy />
      </div>
    </>
  )
}
