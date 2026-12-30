import { Link } from 'react-router'
import { PageHeading } from '../components/PageHeading'
import { Sheet } from '../components/Sheet'

export function NotFoundPage() {
  return (
    <Sheet>
      <PageHeading title="We can’t find that page" />
      <p>
        The link may be old, or it may have been typed incorrectly. You can{' '}
        <Link to="/schemes">browse the schemes</Link> or <Link to="/">go to the home page</Link>.
      </p>
    </Sheet>
  )
}
