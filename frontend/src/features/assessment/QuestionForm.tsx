import { useRef, useState, type SubmitEvent } from 'react'
import { PageHeading } from '../../components/PageHeading'
import type { Question } from '../../services/api'
import styles from './Assessment.module.css'
import { isSame, readNumber, SKIP_WORDS, type Answer, type Skip } from './steps'
import { useSend, type Work } from './useSend'

type Props = {
  question: Question
  answer: Answer | undefined // if they've been here before
  position: number
  left: number // how many could still follow
  part: string
  onAnswer: (answer: Answer, signal: AbortSignal) => Promise<void>
  onResults: Work | undefined // nothing to work with before the first answer
  onBack: (() => void) | undefined
}

export function QuestionForm(props: Props) {
  const { question, answer, position, left, part, onAnswer, onResults, onBack } = props
  const { choices } = question
  const isChoice = choices.length > 0
  const before = answer && 'value' in answer ? answer.value : undefined
  const [picked, setPicked] = useState(() =>
    choices.findIndex(({ value }) => before !== undefined && isSame(value, before)),
  )
  const [typed, setTyped] = useState(isChoice || before === undefined ? '' : String(before))
  const [mistake, setMistake] = useState<{ why: string; count: number } | null>(null)
  const { isSending, send, status } = useSend()
  const form = useRef<HTMLFormElement>(null)
  const skips: Skip[] = question.sensitive ? ['not_sure', 'rather_not_say'] : ['not_sure']
  const describedBy = [question.hint && 'hint', mistake && 'mistake'].filter(Boolean).join(' ')

  function answerWith(given: Answer) {
    setMistake(null)
    void send((signal) => onAnswer(given, signal))
  }

  function submit(event: SubmitEvent) {
    event.preventDefault()
    if (isChoice) {
      if (picked === -1) return refuse('Choose an answer, or “Not sure” if you don’t know.')
      return answerWith({ value: choices[picked].value })
    }
    const number = readNumber(typed, question.lowest ?? 0, question.highest ?? Infinity)
    if (typeof number === 'string') return refuse(number)
    answerWith({ value: number })
  }

  function refuse(why: string) {
    setMistake((last) => ({ why, count: (last?.count ?? 0) + 1 }))
    form.current?.querySelector('input')?.focus()
  }

  return (
    <>
      <div className={styles.progress}>
        <p id="progress">
          <strong>{question.topic}</strong>
          <span>
            Question {position + 1}
            {left > 0 ? `, ${part}` : ', the last one'}
          </span>
        </p>
        <progress aria-labelledby="progress" value={position} max={position + 1 + left} />
      </div>

      {/* The title goes in the browser's history, so it doesn't name a question that may be private. */}
      <PageHeading
        title={`Question ${position + 1}: ${question.topic}`}
        id="question"
        describedBy={question.hint ? 'hint' : undefined}
      >
        {question.question}
      </PageHeading>
      {question.hint && (
        <p id="hint" className={styles.hint}>
          {question.hint}.
        </p>
      )}

      {position === 0 && (
        <p className={styles.hint}>
          Skip anything you like. After this one, you can see your results at any time.
        </p>
      )}

      <form ref={form} onSubmit={submit} noValidate>
        {/* An alert is read out when it appears. The key makes it appear again for the same mistake. */}
        {mistake && (
          <p key={mistake.count} id="mistake" role="alert" className={styles.mistake}>
            <strong>Check your answer:</strong> {mistake.why}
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
              onClick={() => answerWith({ skipped: skip })}
            >
              {SKIP_WORDS[skip]}
            </button>
          ))}
        </div>
        {status}
      </form>

      <div className={styles.actions}>
        {onBack && (
          <button type="button" className={styles.textButton} onClick={onBack}>
            Previous question
          </button>
        )}
        {onResults && (
          <button
            type="button"
            className={styles.textButton}
            aria-disabled={isSending}
            onClick={() => void send(onResults)}
          >
            See results so far
          </button>
        )}
      </div>
    </>
  )
}
