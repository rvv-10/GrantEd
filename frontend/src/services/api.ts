import type { components } from '../types/api'

/** The API's own shapes. `npm run types` writes them, so they can't be mistyped here. */
export type SchemeSummary = components['schemas']['SchemeSummary']

/** Why a request failed, as far as a student needs to know. */
export type Problem = 'unreachable' | 'unavailable' | 'not_found' | 'unexpected'

export class ApiError extends Error {
  readonly problem: Problem

  constructor(problem: Problem) {
    super(`The API request failed: ${problem}`)
    this.name = 'ApiError'
    this.problem = problem
  }
}

const TIME_LIMIT = 15_000 // milliseconds

export function listSchemes(signal: AbortSignal): Promise<SchemeSummary[]> {
  return get('/schemes', signal)
}

/** `signal` stops the request when the student goes to another page before it finishes. */
async function get<T>(path: string, signal: AbortSignal): Promise<T> {
  let response: Response
  try {
    response = await fetch(`/api/v1${path}`, {
      signal: AbortSignal.any([signal, AbortSignal.timeout(TIME_LIMIT)]),
    })
  } catch (error) {
    if (signal.aborted) throw error // they left the page, so nothing went wrong
    throw new ApiError('unreachable')
  }
  if (response.status >= 500) throw new ApiError('unavailable')
  if (response.status === 404) throw new ApiError('not_found')
  if (!response.ok) throw new ApiError('unexpected')
  try {
    return (await response.json()) as T
  } catch {
    throw new ApiError('unexpected')
  }
}
