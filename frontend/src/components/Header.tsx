import { Link, NavLink } from 'react-router'
import { useProgress } from '../features/assessment/AssessmentProvider'
import styles from './Layout.module.css'

export function Logo() {
  return (
    <Link to="/" className={styles.logo} aria-label="GrantEd">
      Grant<span>Ed</span>
    </Link>
  )
}

/** On the home page it sits on the photo: Layout.module.css looks for `data-hero`. */
export function Header() {
  const [{ results }] = useProgress()
  return (
    <header className={`width ${styles.header}`}>
      <Logo />
      <nav aria-label="Main" className={styles.nav}>
        <NavLink to="/how-it-works" className={styles.first}>
          How it works
        </NavLink>
        <NavLink to="/schemes" end>
          <span className={styles.long}>All schemes</span>
          <span className={styles.short}>Schemes</span>
        </NavLink>
        {results && (
          <NavLink to="/results">
            <span className={styles.long}>My results</span>
            <span className={styles.short}>Results</span>
          </NavLink>
        )}
      </nav>
      <Link to="/assessment" className={`button ${styles.start}`}>
        {results ? 'Change answers' : 'Find my support'}
      </Link>
    </header>
  )
}
