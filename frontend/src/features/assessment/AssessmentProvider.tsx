import { createContext, useContext, useState, type ReactNode } from 'react'
import type { Assessment, NextQuestions, Question } from '../../services/api'
import type { Step } from './steps'

type Progress = {
  steps: Step[]
  questions: Question[] | null // null until the first answer. The page uses what its loader got
  possible: NextQuestions['still_possible'] | null // the same
  results: Assessment | null // null until asked for, and again once an answer changes
}

export const NOTHING_YET: Progress = {
  steps: [],
  questions: null,
  possible: null,
  results: null,
}

const Context = createContext<[Progress, (progress: Progress) => void] | null>(null)

/**
 * Keeps the answers and results while the student looks at other pages. They're only ever in this tab's memory:
 * never in the address, `localStorage` or `sessionStorage`. Closing or reloading the tab clears them.
 */
export function AssessmentProvider({ children }: { children: ReactNode }) {
  return <Context value={useState(NOTHING_YET)}>{children}</Context>
}

export function useProgress() {
  const context = useContext(Context)
  if (!context) throw new Error('useProgress needs an AssessmentProvider above it')
  return context
}
