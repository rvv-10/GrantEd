import { useRef, useState, type SubmitEvent } from 'react'
import { Icon } from '../../components/Icon'
import { PageHeading } from '../../components/PageHeading'
import type { Question } from '../../services/api'
import { hintFor } from './art'
import styles from './Assessment.module.css'
import { Glyph, isMap } from './Glyph'
import { isSame, readNumber, SKIP_WORDS, type Answer, type Skip } from './steps'
import { useSend, type Work } from './useSend'

type Props = {
  question: Question
  answer: Answer | undefined // if they've been here before
  position: number
  onAnswer: (answer: Answer, signal: AbortSignal) => Promise<void>
  onResults: Work | undefined // nothing to work with before the first answer
}

/** A choice is sent as soon as it's tapped. A number needs a button, because it takes typing. */
export function QuestionForm({ question, answer, position, onAnswer, onResults }: Props) {
  const { choices } = question
  const isChoice = choices.length > 0
  const [given, setGiven] = useState(answer)
  const [typed, setTyped] = useState(
    !isChoice && answer && 'value' in answer ? String(answer.value) : '',
  )
  const [mistake, setMistake] = useState<{ why: string; count: number } | null>(null)
  const { isSending, send, status } = useSend()
  const box = useRef<HTMLInputElement>(null)
  const skips: Skip[] = question.sensitive ? ['not_sure', 'rather_not_say'] : ['not_sure']
  const hint = hintFor(question)
  const describedBy = [hint && 'hint', mistake && 'mistake'].filter(Boolean).join(' ')

  function answerWith(next: Answer) {
    if (isSending) return
    setMistake(null)
    setGiven(next)
    void send((signal) => onAnswer(next, signal))
  }

  function submit(event: SubmitEvent) {
    event.preventDefault()
    const number = readNumber(typed, question.lowest ?? 0, question.highest ?? Infinity)
    if (typeof number === 'number') return answerWith({ value: number })
    setMistake((last) => ({ why: number, count: (last?.count ?? 0) + 1 }))
    box.current?.focus()
  }

  const isGiven = (value: unknown) =>
    given !== undefined && 'value' in given && isSame(given.value, value as typeof given.value)

  return (
    <>
      <div className={styles.question}>
        <p className={styles.topic}>{question.topic}</p>
        {/* The title goes in the browser's history, so it doesn't name a question that may be private. */}
        <PageHeading
          title={`Question ${position + 1}: ${question.topic}`}
          id="question"
          describedBy={hint ? 'hint' : undefined}
        >
          {question.question}
        </PageHeading>
        {hint && (
          <p id="hint" className={styles.hint}>
            {hint}
          </p>
        )}

        {!isChoice && (
          <form onSubmit={submit} noValidate className={styles.number}>
            <input
              ref={box}
              type="text" // a number box changes when you scroll over it
              inputMode="numeric"
              autoComplete="off"
              aria-labelledby="question"
              aria-describedby={describedBy || undefined}
              aria-invalid={mistake !== null}
              value={typed}
              onChange={(event) => setTyped(event.target.value)}
            />
            <button type="submit" className="button" aria-disabled={isSending}>
              Continue <Icon sign="arrow" />
            </button>
          </form>
        )}
        {/* An alert is read out when it appears. The key makes it appear again for the same mistake. */}
        {mistake && (
          <p key={mistake.count} id="mistake" role="alert" className={styles.mistake}>
            <strong>Check your answer:</strong> {mistake.why}
          </p>
        )}
        <fieldset
          className={`${styles.choices} ${choices.length > 5 ? styles.many : ''}`}
          aria-labelledby="question"
        >
          {choices.map(({ value, label }, index) => (
            <Tile
              key={label}
              className={isMap(question, value) ? styles.place : undefined}
              isGiven={isGiven(value)}
              isSending={isSending}
              onClick={() => answerWith({ value })}
            >
              <Glyph question={question} index={index} />
              <span className={styles.label}>{label}</span>
            </Tile>
          ))}
          {skips.map((skip) => (
            <Tile
              key={skip}
              className={styles.skip}
              isGiven={given !== undefined && 'skipped' in given && given.skipped === skip}
              isSending={isSending}
              onClick={() => answerWith({ skipped: skip })}
            >
              <span className={styles.label}>{SKIP_WORDS[skip]}</span>
            </Tile>
          ))}
        </fieldset>
        {status}
      </div>

      <div className={styles.foot}>
        {onResults ? (
          <button
            type="button"
            className={styles.textButton}
            aria-disabled={isSending}
            onClick={() => void send(onResults)}
          >
            See results so far
          </button>
        ) : (
          <p>After this one, you can see your results at any time.</p>
        )}
        <Privacy />
      </div>
    </>
  )
}

export function Privacy() {
  return <p>Your answers are never stored. Closing or reloading this tab clears them.</p>
}

type TileProps = {
  className?: string
  isGiven: boolean
  isSending: boolean
  onClick: () => void
  children: React.ReactNode
}

function Tile({ className, isGiven, isSending, onClick, children }: TileProps) {
  return (
    <button
      type="button"
      className={className}
      aria-pressed={isGiven}
      aria-disabled={isSending}
      onClick={onClick}
    >
      {children}
      <span className={styles.tick} aria-hidden="true">
        <Icon sign="yes" size={14} />
      </span>
    </button>
  )
}
