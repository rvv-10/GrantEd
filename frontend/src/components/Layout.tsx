import { useEffect, useRef, type MouseEvent } from 'react'
import {
  Link,
  Outlet,
  ScrollRestoration,
  useLocation,
  useNavigation,
  useNavigationType,
} from 'react-router'
import { AssessmentProvider } from '../features/assessment/AssessmentProvider'
import { FiltersProvider } from '../features/schemes/FiltersProvider'
import { SavedProvider } from '../features/schemes/SavedProvider'
import { Edges } from './Edges'
import { Header } from './Header'
import styles from './Layout.module.css'
import { Logo } from './Logo'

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
    <AssessmentProvider>
      <FiltersProvider>
        <SavedProvider>
          <div className={styles.page}>
            <a href="#main" className={styles.skip} onClick={skipToMain}>
              Skip to main content
            </a>
            <Edges />
            <Header />

            {/* A screen reader reads out changes in <output>. It has to be here before the words appear. */}
            <output className={styles.status}>{isLoading && <span>Loading…</span>}</output>

            <main id="main" ref={main} tabIndex={-1} className={`width ${styles.main}`}>
              <Outlet />
            </main>

            <footer className={`width ${styles.footer}`}>
              <div className="panel pane">
                <Logo />
                <nav aria-label="Footer">
                  <Link to="/assessment">Find my support</Link>
                  <Link to="/schemes">All schemes</Link>
                  <Link to="/how-it-works">How it works</Link>
                  <Link to="/privacy">Privacy</Link>
                </nav>
                <p className="muted">
                  Guidance, not a decision. Check the official page before you apply.
                </p>
              </div>
            </footer>
          </div>
          <ScrollRestoration />
        </SavedProvider>
      </FiltersProvider>
    </AssessmentProvider>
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
