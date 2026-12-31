import { createContext, useContext, useState, type ReactNode } from 'react'
import { NOTICE_DATE } from '../../notice'
import type { Assessment, NextQuestions, Question } from '../../services/api'
import { readKept, writeKept } from './keeping'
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
  deleteAnswers: () => void
}

const Context = createContext<Store | null>(null)

/**
 * Holds the answers and results while the student looks at other pages. `keeping.ts` has a copy of
 * the answers for this tab, so a reload doesn't lose them. The results are worked out again.
 */
export function AssessmentProvider({ children }: { children: ReactNode }) {
  const [start] = useState(() => readKept())
  const [progress, setProgress] = useState<Progress>({ ...NOTHING_YET, steps: start.steps })
  const [notice, setNotice] = useState(start.notice)

  const store: Store = {
    progress,
    setProgress(next) {
      setProgress(next)
      if (next.steps !== progress.steps) writeKept({ steps: next.steps, notice })
    },
    hasSeenNotice: notice === NOTICE_DATE,
    sayNoticeSeen() {
      setNotice(NOTICE_DATE)
      writeKept({ steps: progress.steps, notice: NOTICE_DATE })
    },
    deleteAnswers() {
      setProgress(NOTHING_YET)
      writeKept({ steps: [], notice })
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
