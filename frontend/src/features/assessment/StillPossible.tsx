import { useState } from 'react'
import { Icon, KindIcon } from '../../components/Icon'
import { Photo, type PhotoName } from '../../components/Photo'
import { KIND_CODES, kindOf, KINDS } from '../../kinds'
import type { NextQuestions } from '../../services/api'
import styles from './StillPossible.module.css'

type Counts = { possible: number; total: number }

/** How the choice narrows. A panel beside the question, and a drawer under it on a phone. */
export function StillPossible(props: {
  counts: NextQuestions['still_possible']
  photo: PhotoName
}) {
  const [isOpen, setIsOpen] = useState(false)
  const all = add(props.counts)
  if (all.total === 0) return null
  const kinds = KIND_CODES.map((kind) => ({
    kind,
    ...add(props.counts.filter((count) => kindOf(count) === kind)),
  })).filter(({ total }) => total > 0)
  const isFew = kinds.every(({ total }) => total <= 12)

  return (
    <aside
      aria-label="Schemes still possible"
      className={`panel petrol ${styles.panel}`}
      data-open={isOpen}
    >
      <Photo name={props.photo} className={styles.photo} />
      <p className={styles.figure}>
        {all.possible}
        <small>of {all.total} still possible</small>
      </p>
      <button
        type="button"
        className={styles.handle}
        aria-expanded={isOpen}
        onClick={() => setIsOpen(!isOpen)}
      >
        <b aria-hidden="true">{all.possible}</b>
        <span className="visually-hidden">
          {all.possible} of {all.total} schemes still possible. Show them by kind
        </span>
        <Meter {...all} asDots={all.total <= 18} />
        <Icon sign="down" size={24} />
      </button>
      {/* The open drawer scrolls on a short screen, and Safari lets no keyboard in without this. */}
      {/* oxlint-disable-next-line jsx-a11y/no-noninteractive-tabindex */}
      <ul role="list" aria-label="By kind" tabIndex={isOpen ? 0 : undefined}>
        {kinds.map(({ kind, possible, total }) => (
          <li key={kind} className={possible === 0 ? styles.none : undefined}>
            <KindIcon kind={kind} />
            <span className={styles.name}>{KINDS[kind].name}</span>
            <Meter possible={possible} total={total} asDots={isFew} />
            <b>{possible}</b>
          </li>
        ))}
      </ul>
    </aside>
  )
}

/** A dot for each scheme, or one bar if there are too many to count. The number is beside it. */
function Meter({ possible, total, asDots }: Counts & { asDots: boolean }) {
  if (!asDots) {
    return (
      <span className={styles.bar} aria-hidden="true">
        <i style={{ width: `${(possible / total) * 100}%` }} />
      </span>
    )
  }
  return (
    <span className={styles.dots} aria-hidden="true">
      {Array.from({ length: total }, (_, index) => (
        <i key={index} data-out={index >= possible} />
      ))}
    </span>
  )
}

function add(counts: Counts[]): Counts {
  return {
    possible: counts.reduce((sum, { possible }) => sum + possible, 0),
    total: counts.reduce((sum, { total }) => sum + total, 0),
  }
}
