import { useEffect } from 'react'
import { useLoaderData, useLocation, useNavigate } from 'react-router'
import { evaluate, listQuestions, type NextQuestions } from '../../services/api'
import styles from './Assessment.module.css'
import { NOTHING_YET, useProgress } from './AssessmentProvider'
import { QuestionForm } from './QuestionForm'
import { ReviewAnswers } from './ReviewAnswers'
import { remaining, tidy, toAnswers, withAnswer, type Answer } from './steps'

/**
 * One question at a time, then a page to check the answers. The API decides what to ask next.
 *
 * Each question is an entry in the browser's history, so the Back button goes to the one before.
 * The entry holds only the question's position, never the answer.
 */
export function AssessmentPage() {
  const start = useLoaderData<NextQuestions>()
  const [{ steps, questions }, setProgress] = useProgress()
  const { state } = useLocation()
  const navigate = useNavigate()

  const left = remaining(steps, questions ?? start.questions)
  const position = Math.min(state?.position ?? steps.length, steps.length)
  const earlier = steps.at(position)
  const question = earlier?.question ?? left.at(0)

  // Someone who arrives by a link has no position yet. Without one, Back couldn't return here.
  const isUnplaced = state?.position === undefined
  useEffect(() => {
    if (isUnplaced) void navigate('/assessment', { replace: true, state: { position } })
  }, [isUnplaced, navigate, position])

  // The number of questions still open is a worst case, and scares people off. The parts don't.
  const parts = [...new Set([...steps.map((step) => step.question), ...left].map((q) => q.topic))]

  function goTo(place: number) {
    void navigate('/assessment', { state: { position: place, focusHeading: true } })
  }

  function startAgain() {
    setProgress(NOTHING_YET)
    goTo(0)
  }

  async function send(answer: Answer, signal: AbortSignal) {
    if (!question) return
    const answered = withAnswer(steps, { question, answer })
    const next = await listQuestions(toAnswers(answered), signal)
    const tidied = tidy(answered, next)
    setProgress({ steps: tidied, questions: next.questions, results: null })
    goTo(tidied.length)
  }

  async function showResults(signal: AbortSignal) {
    const results = await evaluate(toAnswers(steps), signal)
    setProgress({ steps, questions, results })
    void navigate('/results')
  }

  return (
    <div className={styles.assessment}>
      {question ? (
        <QuestionForm
          key={`${position} ${steps.length} ${question.name}`} // a fresh form for each question
          question={question}
          answer={earlier?.answer}
          position={position}
          left={(earlier ? steps.length - position : 0) + left.length - 1}
          part={`part ${parts.indexOf(question.topic) + 1} of ${parts.length}`}
          onAnswer={send}
          onResults={steps.length > 0 ? showResults : undefined}
          onBack={position > 0 ? () => goTo(position - 1) : undefined}
        />
      ) : (
        <ReviewAnswers
          steps={steps}
          onResults={showResults}
          onChange={goTo}
          onStartAgain={startAgain}
        />
      )}
      <p className={styles.privacy}>
        Your answers choose your next question and work out your results. They’re never stored.
        Closing or reloading this tab clears them.
      </p>
    </div>
  )
}
