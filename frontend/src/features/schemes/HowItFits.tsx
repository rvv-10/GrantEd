import { Link } from 'react-router'
import { Mark } from '../../components/Mark'
import type { Line, Result } from '../../services/api'
import { useOpenQuestions } from '../assessment/useOpenQuestions'
import { MARKS } from './marks'
import styles from './Scheme.module.css'

const ORDER: Line['mark'][] = ['yes', 'ask', 'no', 'open']

/** What the answers make of this scheme, above the list of what it asks for. */
export function HowItFits({ result }: { result?: Result }) {
  const questions = useOpenQuestions(result?.questions ?? [])
  if (!result) return null // no answers yet, or it's only for students at another college
  const marks = result.lines.map(({ mark }) => mark)
  const groups = ORDER.map((mark) => ({ mark, of: marks.filter((other) => other === mark) }))
  const used = groups.filter(({ of }) => of.length > 0)
  return (
    <div className={styles.fits}>
      <div className={styles.meter} aria-hidden="true">
        {used.flatMap(({ mark, of }) => of.map((_, n) => <i key={mark + n} data-mark={mark} />))}
      </div>
      <ul role="list" className={styles.legend}>
        {used.map(({ mark, of }) => (
          <li key={mark}>
            <Mark outcome={MARKS[mark].outcome} />
            <span>
              <strong>{of.length}</strong> {MARKS[mark].words}
            </span>
          </li>
        ))}
      </ul>
      {result.near_limit && (
        <p>
          Your household’s income is over the limit, and everything else fits. If you’re only just
          over, ask the provider before you give up on it.
        </p>
      )}
      {result.needs_exception && (
        <p>Something you said doesn’t fit, but it makes exceptions. The provider decides.</p>
      )}
      {questions.length > 0 && (
        <div className={styles.settle}>
          <p>Questions that would settle it</p>
          <ul role="list">
            {questions.map(({ name, words, position }) => (
              <li key={name}>
                <Link
                  to="/assessment"
                  state={{ position, focusHeading: true }}
                  className="pill-link"
                >
                  {words}
                </Link>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}
