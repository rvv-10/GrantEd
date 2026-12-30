import { Icon } from '../../components/Icon'
import styles from './Assessment.module.css'
import type { Part } from './steps'

type Props = { parts: Part[]; current: number; onGoTo: (position: number) => void }

/** How far along: one line for each part, not each question, because the questions depend on you. */
export function Parts({ parts, current, onGoTo }: Props) {
  return (
    <>
      <ol role="list" className={styles.parts} aria-label="Parts">
        {parts.map(({ topic, first, share }, index) => {
          const line = <i style={{ '--share': `${share * 100}%` }} />
          return (
            <li key={topic} aria-current={index === current ? 'step' : undefined}>
              {first !== null && index !== current ? (
                <button type="button" aria-label={`Go to ${topic}`} onClick={() => onGoTo(first)}>
                  {line}
                </button>
              ) : (
                <span>
                  <span className="visually-hidden">{topic}</span>
                  {line}
                </span>
              )}
            </li>
          )
        })}
      </ol>
      <p className={styles.count}>
        <span className="visually-hidden">Part </span>
        {current + 1} <span className="muted">/ {parts.length}</span>
      </p>
    </>
  )
}

export function BackButton({ onClick }: { onClick: () => void }) {
  return (
    <button type="button" className={styles.back} aria-label="Previous question" onClick={onClick}>
      <Icon sign="back" size={22} />
    </button>
  )
}
