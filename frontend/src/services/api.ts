import type { components } from '../types/api'

/** The API's own shapes. `npm run types` writes them, so they can't be mistyped here. */
export type ListedScheme = components['schemas']['ListedScheme']
export type SchemeDetail = components['schemas']['SchemeDetail']
export type Version = components['schemas']['Version']
export type RuleGroup = components['schemas']['RuleGroup']
export type Requirement = components['schemas']['Requirement']
export type Fact = components['schemas']['Fact']
export type Answers = components['schemas']['Answers']
export type Question = components['schemas']['Question']
export type Choice = components['schemas']['Choice']
export type NextQuestions = components['schemas']['NextQuestions']
export type Assessment = components['schemas']['Assessment']
export type Result = components['schemas']['Result']
export type Line = components['schemas']['Line']
export type Reason = components['schemas']['Reason']
export type Window = components['schemas']['Window']
export type Amount = components['schemas']['Amount']
export type Review = components['schemas']['Review']
export type RecordStatus = components['schemas']['Record'] // `Record` is TypeScript's own word
export type PageChange = components['schemas']['PageChange']

/** Why a request failed, as far as a student needs to know. */
export type Problem = 'unreachable' | 'unavailable' | 'not_found' | 'refused' | 'unexpected'

export class ApiError extends Error {
  readonly problem: Problem

  constructor(problem: Problem) {
    super(`The API request failed: ${problem}`)
    this.name = 'ApiError'
    this.problem = problem
  }
}

const TIME_LIMIT = 15_000 // milliseconds

export function listSchemes(signal: AbortSignal): Promise<ListedScheme[]> {
  return request('/schemes', signal)
}

export function readScheme(id: string, signal: AbortSignal): Promise<SchemeDetail> {
  return request(`/schemes/${encodeURIComponent(id)}`, signal)
}

/** The questions still worth asking after these answers. Send `{}` to start. */
export function listQuestions(answers: Answers, signal: AbortSignal): Promise<NextQuestions> {
  return request('/eligibility/questions', signal, answers)
}

/** How these answers fit every scheme. Nothing is stored. */
export function evaluate(answers: Answers, signal: AbortSignal): Promise<Assessment> {
  return request('/eligibility/evaluate', signal, answers)
}

/** For the admin page. Caddy asks for a password first. */
export function readReview(signal: AbortSignal): Promise<Review> {
  return request('/admin/review', signal)
}

/** `signal` stops the request when the student goes to another page before it finishes. */
async function request<T>(path: string, signal: AbortSignal, body?: object): Promise<T> {
  let response: Response
  try {
    response = await fetch(`/api/v1${path}`, {
      ...(body && {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      }),
      signal: AbortSignal.any([signal, AbortSignal.timeout(TIME_LIMIT)]),
    })
  } catch (error) {
    if (signal.aborted) throw error // they left the page, so nothing went wrong
    throw new ApiError('unreachable')
  }
  if (response.status >= 500) throw new ApiError('unavailable')
  if (response.status === 404) throw new ApiError('not_found')
  if (response.status === 422) throw new ApiError('refused')
  if (!response.ok) throw new ApiError('unexpected')
  try {
    return (await response.json()) as T
  } catch {
    throw new ApiError('unexpected')
  }
}
