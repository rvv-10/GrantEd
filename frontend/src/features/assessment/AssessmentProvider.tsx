import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { NOTICE_DATE } from '../../notice'
import type { Assessment, NextQuestions, Question } from '../../services/api'
import { deleteKept, inThirtyDays, readKept, wasDeletedElsewhere, writeKept } from './keeping'
import type { Step } from './steps'

type Progress = {
  steps: Step[]
  questions: Question[] | null // null until the first answer. The page uses what its loader got
  possible: NextQuestions['still_possible'] | null // the same
  results: Assessment | null // null until asked for, and again once an answer changes
}

const NOTHING_YET: Progress = { steps: [], questions: null, possible: null, results: null }

type Store = {
  progress: Progress
  setProgress: (progress: Progress) => void
  hasSeenNotice: boolean
  sayNoticeSeen: () => void
  until: number | null // when what's kept on this device is deleted. null: only this tab has it
  keep: () => boolean // false if the browser refused
  stopKeeping: () => void
  deleteAnswers: () => void
}

const Context = createContext<Store | null>(null)

/**
 * Holds the answers and results while the student looks at other pages. `keeping.ts` has a copy of
 * the answers in this browser, so a reload doesn't lose them. The results are worked out again.
 */
export function AssessmentProvider({ children }: { children: ReactNode }) {
  const [start] = useState(() => readKept())
  const [progress, setProgress] = useState<Progress>({ ...NOTHING_YET, steps: start.steps })
  const [notice, setNotice] = useState(start.notice)
  const [until, setUntil] = useState(start.until)

  /** If this device can't keep them, this tab still does. */
  function save(steps: Step[], seen: string | null, end: number | null): boolean {
    const isDone = writeKept({ steps, notice: seen, until: end })
    if (!isDone && end !== null) {
      deleteKept() // or an older set of answers would be left behind
      writeKept({ steps, notice: seen, until: null })
    }
    setUntil(isDone ? end : null)
    return isDone
  }

  // What's deleted in one tab must not be put back by the next answer in another.
  useEffect(() => {
    const onStorage = (event: StorageEvent) => {
      if (wasDeletedElsewhere(event)) setUntil(null)
    }
    window.addEventListener('storage', onStorage)
    return () => window.removeEventListener('storage', onStorage)
  }, [])

  const store: Store = {
    progress,
    setProgress(next) {
      setProgress(next)
      if (next.steps !== progress.steps) {
        save(next.steps, notice, until === null ? null : inThirtyDays())
      }
    },
    hasSeenNotice: notice === NOTICE_DATE,
    sayNoticeSeen() {
      setNotice(NOTICE_DATE)
      save(progress.steps, NOTICE_DATE, until)
    },
    until,
    keep: () => save(progress.steps, notice, inThirtyDays()),
    stopKeeping() {
      deleteKept()
      save(progress.steps, notice, null)
    },
    deleteAnswers() {
      deleteKept()
      setProgress(NOTHING_YET)
      save([], notice, null)
    },
  }
  return <Context value={store}>{children}</Context>
}

export function useAnswers(): Store {
  const store = useContext(Context)
  if (!store) throw new Error('useAnswers needs an AssessmentProvider above it')
  return store
}

export function useProgress() {
  const { progress, setProgress } = useAnswers()
  return [progress, setProgress] as const
}
