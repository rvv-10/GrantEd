import { useEffect, useRef, type MouseEvent } from 'react'
import {
  Link,
  NavLink,
  Outlet,
  ScrollRestoration,
  useLocation,
  useNavigation,
  useNavigationType,
} from 'react-router'
import { AssessmentProvider } from '../features/assessment/AssessmentProvider'
import { FiltersProvider } from '../features/schemes/FiltersProvider'
import styles from './Layout.module.css'

/** The header, footer and loading message around every page. */
export function Layout() {
  const isLoading = useNavigation().state !== 'idle'
  const main = useFocusOnPageChange()

  // Following "#main" would add an entry to the browser's history without the question's position,
  // and the assessment would jump to another question. So only the focus moves.
  function skipToMain(event: MouseEvent) {
    event.preventDefault()
    main.current?.focus()
  }

  return (
    <div className={styles.page}>
      <a href="#main" className={styles.skip} onClick={skipToMain}>
        Skip to main content
      </a>
      <header className={styles.header}>
        <div className={styles.inner}>
          <Link to="/" className={styles.brand}>
            Grant<span className={styles.ed}>Ed</span>
          </Link>
          <nav aria-label="Main" className={styles.nav}>
            <NavLink to="/assessment" className={styles.navLink}>
              What fits you
            </NavLink>
            <NavLink to="/schemes" className={styles.navLink}>
              Schemes
            </NavLink>
          </nav>
        </div>
      </header>

      {/* A screen reader reads out changes in <output>. It has to be here before the words appear. */}
      <output className={styles.status}>{isLoading && <span>Loading…</span>}</output>

      <main id="main" ref={main} tabIndex={-1} className={styles.main}>
        <AssessmentProvider>
          <FiltersProvider>
            <Outlet />
          </FiltersProvider>
        </AssessmentProvider>
      </main>

      <footer className={styles.footer}>
        <div className={styles.inner}>
          <p>
            GrantEd gives guidance, not official decisions. Only the provider can decide, so check
            their page before you apply.
          </p>
          <p>
            An AI assistant (Claude) researches the schemes and checks them against official pages.
            The providers haven’t confirmed them.
          </p>
        </div>
      </footer>
      <ScrollRestoration />
    </div>
  )
}

/**
 * On an ordinary website, a new page starts a screen reader at the top. Here only part of the page
 * is swapped, so nothing would be said. Moving focus to the new heading reads it out.
 */
function useFocusOnPageChange() {
  const main = useRef<HTMLElement>(null)
  const { pathname, key, state } = useLocation()
  const isBackOrForward = useNavigationType() === 'POP'
  const last = useRef({ pathname, key })

  useEffect(() => {
    if (last.current.key === key) return // the first page: leave focus where the browser put it
    const isNewPage =
      last.current.pathname !== pathname || isBackOrForward || state?.focusHeading === true
    last.current = { pathname, key }
    if (isNewPage) main.current?.querySelector('h1')?.focus({ preventScroll: true })
  }, [pathname, key, state, isBackOrForward])

  return main
}
