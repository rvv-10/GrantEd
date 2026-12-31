import { useEffect } from 'react'
import { useLoaderData, useLocation, useNavigate } from 'react-router'
import { evaluate, listQuestions } from '../../services/api'
import { photoFor } from './art'
import styles from './Assessment.module.css'
import { useAnswers } from './AssessmentProvider'
import { BackButton, Parts } from './Parts'
import { PrivacyStep } from './PrivacyStep'
import { QuestionForm } from './QuestionForm'
import type { Start } from './restore'
import { ReviewAnswers } from './ReviewAnswers'
import { partsOf, remaining, tidy, toAnswers, withAnswer, type Answer } from './steps'
import { StillPossible } from './StillPossible'

/**
 * What happens to the answers, then one question at a time, then a page to check them. The API
 * decides what to ask next.
 *
 * Each question is an entry in the browser's history, so the Back button goes to the one before.
 * The entry holds only the question's position, never the answer.
 */
export function AssessmentPage() {
  const start = useLoaderData<Start>()
  const { progress, setProgress, hasSeenNotice, sayNoticeSeen, deleteAnswers } = useAnswers()
  const { state } = useLocation()
  const navigate = useNavigate()

  // After a reload, the answers are there but the questions that follow from them aren't.
  const isRestoring = progress.questions === null && progress.steps.length > 0
  const restored = isRestoring ? start.kept : null
  const steps = isRestoring ? (restored?.steps ?? []) : progress.steps
  const questions = progress.questions ?? (restored?.next ?? start.fresh).questions
  const possible = progress.possible ?? (restored?.next ?? start.fresh).still_possible

  const left = remaining(steps, questions)
  const position = Math.min(state?.position ?? steps.length, steps.length)
  const earlier = steps.at(position)
  const question = earlier?.question ?? left.at(0)

  // Someone who arrives by a link has no position yet. Without one, Back couldn't return here.
  const isUnplaced = state?.position === undefined
  useEffect(() => {
    if (isUnplaced) void navigate('/assessment', { replace: true, state: { position } })
  }, [isUnplaced, navigate, position])

  const parts = partsOf(steps, left)

  function goTo(place: number) {
    void navigate('/assessment', { state: { position: place, focusHeading: true } })
  }

  function startAgain() {
    deleteAnswers()
    goTo(0)
  }

  function begin() {
    sayNoticeSeen()
    void navigate('/assessment', { replace: true, state: { position, focusHeading: true } })
  }

  async function send(answer: Answer, signal: AbortSignal) {
    if (!question) return
    const answered = withAnswer(steps, { question, answer })
    const [next] = await Promise.all([listQuestions(toAnswers(answered), signal), aMoment()])
    if (signal.aborted) return
    const tidied = tidy(answered, next)
    setProgress({
      steps: tidied,
      questions: next.questions,
      possible: next.still_possible,
      results: null,
    })
    goTo(tidied.length)
  }

  async function showResults(signal: AbortSignal) {
    const results = await evaluate(toAnswers(steps), signal)
    setProgress({ steps, questions, possible, results })
    void navigate('/results')
  }

  if (!hasSeenNotice && question) {
    return (
      <div className={styles.assessment} data-focused>
        <section className={`panel frost ${styles.sheet}`}>
          <PrivacyStep hasAnswers={steps.length > 0} onStart={begin} />
        </section>
        <StillPossible counts={possible} photo={photoFor(undefined)} />
      </div>
    )
  }

  return (
    <div className={styles.assessment} data-focused>
      <section className={`panel frost ${styles.sheet}`}>
        {isRestoring && !restored && (
          <p className={styles.notice}>
            Our questions have changed since your last visit, so we need to ask again. Sorry.
          </p>
        )}
        {(question || position > 0) && (
          <div className={styles.top}>
            {position > 0 && <BackButton onClick={() => goTo(position - 1)} />}
            {question && (
              <Parts
                parts={parts}
                current={parts.findIndex(({ topic }) => topic === question.topic)}
                onGoTo={goTo}
              />
            )}
          </div>
        )}
        {question ? (
          <QuestionForm
            key={`${position} ${steps.length} ${question.name}`} // a fresh form for each question
            question={question}
            answer={earlier?.answer}
            position={position}
            onAnswer={send}
            onResults={steps.length > 0 ? showResults : undefined}
          />
        ) : (
          <ReviewAnswers
            steps={steps}
            onResults={showResults}
            onChange={goTo}
            onStartAgain={startAgain}
          />
        )}
      </section>
      <StillPossible counts={possible} photo={photoFor(question)} />
    </div>
  )
}

/** The reply is often instant. Without a moment to see the tick, the question just vanishes. */
function aMoment(): Promise<void> {
  const isCalm = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches ?? true
  return new Promise((resolve) => setTimeout(resolve, isCalm ? 0 : 180))
}
