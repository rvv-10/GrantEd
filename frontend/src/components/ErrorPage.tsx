import { useLocation, useNavigate, useRouteError } from 'react-router'
import { ApiError, type Problem } from '../services/api'
import { PageHeading } from './PageHeading'

const MESSAGES: Record<Problem, { title: string; advice: string }> = {
  unreachable: {
    title: "We can't reach GrantEd",
    advice: 'Check your internet connection, then try again.',
  },
  unavailable: {
    title: "GrantEd isn't available right now",
    advice: 'This is a problem on our side. Please try again in a few minutes.',
  },
  not_found: {
    title: "We can't find that",
    advice: 'The link may be old, or it may have been typed incorrectly.',
  },
  unexpected: {
    title: 'Something went wrong',
    advice: 'This is a problem on our side. Trying again may help.',
  },
}

/** Shown in place of a page that failed. It never shows the technical error. */
export function ErrorPage() {
  const error = useRouteError()
  const navigate = useNavigate()
  const { pathname, search } = useLocation()
  const { title, advice } = MESSAGES[error instanceof ApiError ? error.problem : 'unexpected']

  function tryAgain() {
    // Going to the same address runs its loader again. The button disappears if that works, so ask
    // the layout to move focus to the new heading.
    void navigate(pathname + search, { replace: true, state: { focusHeading: true } })
  }

  return (
    <>
      <PageHeading title={title} />
      <p>{advice}</p>
      <button type="button" className="button" onClick={tryAgain}>
        Try again
      </button>
    </>
  )
}
