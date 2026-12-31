import { useRef, useState } from 'react'
import { date } from '../../words'
import styles from './Keeping.module.css'
import { useAnswers } from './AssessmentProvider'
import { DAYS_KEPT } from './keeping'

/**
 * Where the answers are now, and the choice to keep them on this device. That's optional, so it
 * needs a yes of its own, after saying what it means (S.I. 336 of 2011, regulation 5).
 */
export function Keeping({ canDelete = false }: { canDelete?: boolean }) {
  const { progress, until, keep, stopKeeping, deleteAnswers } = useAnswers()
  const [isAsking, setIsAsking] = useState(false)
  const [message, setMessage] = useState('')
  const toggle = useRef<HTMLButtonElement>(null)
  const isKept = until !== null

  function close(words: string) {
    setIsAsking(false)
    setMessage(words)
    toggle.current?.focus() // the button they pressed is gone
  }

  return (
    <div className={styles.keeping}>
      <p>
        {isKept
          ? `Your answers are saved in this browser until ${date(new Date(until).toISOString().slice(0, 10))}.`
          : 'Your answers stay in this tab until you close it.'}{' '}
        <button
          ref={toggle}
          type="button"
          aria-expanded={isKept ? undefined : isAsking}
          onClick={() => {
            if (!isKept) return setIsAsking(!isAsking)
            stopKeeping()
            close('Not saved any more. They’re only in this tab.')
          }}
        >
          {isKept ? 'Stop saving them' : 'Save for later'}
        </button>
        {canDelete && progress.steps.length > 0 && (
          <button type="button" onClick={deleteAnswers}>
            Delete my answers
          </button>
        )}
      </p>
      {isAsking && !isKept && (
        <div className={styles.ask}>
          <p>
            This browser will keep your answers for {DAYS_KEPT} days after your last change, so you
            can come back to them. GrantEd never gets a copy, and you can delete them at any time.
            Don’t do this on a shared computer: anyone who uses it could see them.
          </p>
          <button
            type="button"
            className="button"
            onClick={() =>
              close(keep() ? '' : 'Your browser wouldn’t save them. They’re still in this tab.')
            }
          >
            Save my answers here
          </button>
          <button type="button" onClick={() => close('')}>
            Not now
          </button>
        </div>
      )}
      <output>{message}</output>
    </div>
  )
}
