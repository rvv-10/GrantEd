import { Link, useLocation, useNavigate, useRouteError } from 'react-router'
import { ApiError } from '../services/api'
import { MESSAGES } from './messages'
import { PageHeading } from './PageHeading'
import { Sheet } from './Sheet'

/** Shown in place of a page that failed. It never shows the technical error. */
export function ErrorPage() {
  const error = useRouteError()
  const navigate = useNavigate()
  const { pathname, search } = useLocation()
  const problem = error instanceof ApiError ? error.problem : 'unexpected'
  const { title, advice } = MESSAGES[problem]

  function tryAgain() {
    // Going to the same address runs its loader again. The button disappears if that works, so ask
    // the layout to move focus to the new heading.
    void navigate(pathname + search, { replace: true, state: { focusHeading: true } })
  }

  return (
    <Sheet>
      <PageHeading title={title} />
      <p>{advice}</p>
      {problem === 'not_found' ? (
        <Link to="/schemes" className="button">
          See every scheme
        </Link>
      ) : (
        <button type="button" className="button" onClick={tryAgain}>
          Try again
        </button>
      )}
    </Sheet>
  )
}
