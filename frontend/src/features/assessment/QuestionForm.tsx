import { useEffect, useRef, useState, type SubmitEvent } from 'react'
import { MESSAGES } from '../../components/messages'
import { PageHeading } from '../../components/PageHeading'
import { ApiError, type Question } from '../../services/api'
import styles from './Assessment.module.css'
import { isSame, readNumber, SKIP_WORDS, type Answer, type Skip } from './steps'

type Props = {
  question: Question
  answer: Answer | undefined // if they've been here before
  position: number
  left: number // how many could still follow
  onAnswer: (answer: Answer, signal: AbortSignal) => Promise<void>
  onBack: (() => void) | undefined
}

export function QuestionForm(props: Props) {
  const { question, answer, position, left, onAnswer, onBack } = props
  const { choices } = question
  const isChoice = choices.length > 0
  const before = answer && 'value' in answer ? answer.value : undefined
  const [picked, setPicked] = useState(() =>
    choices.findIndex(({ value }) => before !== undefined && isSame(value, before)),
  )
  const [typed, setTyped] = useState(isChoice || before === undefined ? '' : String(before))
  const [mistake, setMistake] = useState<string | null>(null)
  const [problem, setProblem] = useState<string | null>(null)
  const [isSending, setIsSending] = useState(false)
  const form = useRef<HTMLFormElement>(null)
  const request = useRef<AbortController>(null)
  const skips: Skip[] = question.sensitive ? ['not_sure', 'rather_not_say'] : ['not_sure']
  const describedBy = [question.hint && 'hint', mistake && 'mistake'].filter(Boolean).join(' ')

  // Leaving this question cancels its request, so a late reply can't move the student.
  useEffect(() => () => request.current?.abort(), [])

  async function send(given: Answer) {
    if (isSending) return // a second click
    const controller = new AbortController()
    request.current = controller
    setMistake(null)
    setProblem(null)
    setIsSending(true)
    try {
      await onAnswer(given, controller.signal)
    } catch (error) {
      if (controller.signal.aborted) return
      const { title, advice } = MESSAGES[error instanceof ApiError ? error.problem : 'unexpected']
      setProblem(`${title}. ${advice} Your answers so far are still here.`)
      setIsSending(false)
    }
  }

  function submit(event: SubmitEvent) {
    event.preventDefault()
    if (isChoice) {
      if (picked === -1) return refuse('Choose an answer, or “Not sure” if you don’t know.')
      return void send({ value: choices[picked].value })
    }
    const number = readNumber(typed, question.lowest ?? 0, question.highest ?? Infinity)
    if (typeof number === 'string') return refuse(number)
    void send({ value: number })
  }

  function refuse(why: string) {
    setMistake(why)
    form.current?.querySelector('input')?.focus() // this also reads the message out
  }

  return (
    <>
      <div className={styles.progress}>
        <p id="progress">
          <strong>{question.topic}</strong>
          <span>
            Question {position + 1}
            {left > 0 ? `, with up to ${left} more` : ', the last one'}
          </span>
        </p>
        <progress aria-labelledby="progress" value={position} max={position + 1 + left} />
      </div>

      {/* The title goes in the browser's history, so it doesn't name a question that may be private. */}
      <PageHeading title={`Question ${position + 1}: ${question.topic}`} id="question">
        {question.question}
      </PageHeading>
      {question.hint && (
        <p id="hint" className={styles.hint}>
          {question.hint}.
        </p>
      )}

      <form ref={form} onSubmit={submit} noValidate>
        {mistake && (
          <p id="mistake" className={styles.mistake}>
            <strong>Check your answer:</strong> {mistake}
          </p>
        )}
        {isChoice ? (
          <fieldset
            className={styles.choices}
            aria-labelledby="question"
            aria-describedby={describedBy || undefined}
          >
            {choices.map(({ label }, index) => (
              <label key={label} className={styles.choice}>
                <input
                  type="radio"
                  name={question.name}
                  checked={picked === index}
                  onChange={() => setPicked(index)}
                />
                {label}
              </label>
            ))}
          </fieldset>
        ) : (
          <input
            type="text" // a number box changes when you scroll over it
            inputMode="numeric"
            autoComplete="off"
            className={styles.number}
            aria-labelledby="question"
            aria-describedby={describedBy || undefined}
            aria-invalid={mistake !== null}
            value={typed}
            onChange={(event) => setTyped(event.target.value)}
          />
        )}

        <div className={styles.actions}>
          <button type="submit" className="button" aria-disabled={isSending}>
            Continue
          </button>
          {skips.map((skip) => (
            <button
              key={skip}
              type="button"
              className={styles.skip}
              aria-disabled={isSending}
              onClick={() => void send({ skipped: skip })}
            >
              {SKIP_WORDS[skip]}
            </button>
          ))}
        </div>
        <p role="alert" className={problem ? styles.mistake : undefined}>
          {problem}
        </p>
      </form>

      {onBack && (
        <button type="button" className={styles.textButton} onClick={onBack}>
          Previous question
        </button>
      )}
    </>
  )
}
