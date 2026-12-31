import {
  ApiError,
  evaluate,
  listQuestions,
  type Assessment,
  type NextQuestions,
} from '../../services/api'
import { readKept } from './keeping'
import { tidy, toAnswers, type Step } from './steps'

/** What the questions start from: nothing, or the answers this browser has from before. */
export type Start = { fresh: NextQuestions; kept: { steps: Step[]; next: NextQuestions } | null }

export async function loadAssessment(signal: AbortSignal): Promise<Start> {
  const { steps } = readKept()
  const [fresh, kept] = await Promise.all([
    listQuestions({}, signal),
    steps.length > 0 ? restore(steps, signal) : null,
  ])
  return { fresh, kept }
}

/**
 * Null if the API no longer accepts these answers, because a question changed since. Guessing which
 * one would risk a wrong result, so the student is asked again.
 */
export async function restore(steps: Step[], signal: AbortSignal) {
  try {
    const next = await listQuestions(toAnswers(steps), signal)
    return { steps: tidy(steps, next), next }
  } catch (error) {
    if (error instanceof ApiError && error.problem === 'refused') return null
    throw error
  }
}

/** Results are never kept, so after a reload they're worked out again from the answers. */
export async function restoreResults(
  steps: Step[],
  signal: AbortSignal,
): Promise<{ steps: Step[]; next: NextQuestions; results: Assessment } | null> {
  const restored = await restore(steps, signal)
  return restored && { ...restored, results: await evaluate(toAnswers(restored.steps), signal) }
}
