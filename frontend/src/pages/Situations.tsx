import { useId } from 'react'
import { Link } from 'react-router'
import { Icon } from '../components/Icon'
import { Island } from '../components/Island'
import { Notched } from '../components/Notched'
import { Photo, type PhotoName } from '../components/Photo'
import type { ListedScheme } from '../services/api'
import { headline } from '../words'
import styles from './HomePage.module.css'

/** Help that students often don't know about, starting from the student and not the scheme. */
const SITUATIONS: { id: string; title: string; photo: PhotoName | 'map' }[] = [
  { id: 'SCH-ROI-RTC', title: 'I pay rent', photo: 'rent' },
  { id: 'SCH-ROI-SAF', title: 'I’ve run out of money', photo: 'family' },
  { id: 'SCH-NI-SCL', title: 'I’m from the North, studying in the Republic', photo: 'map' },
  { id: 'SCH-ROI-SUSI-MAINT', title: 'I missed the SUSI deadline', photo: 'deadline' },
  { id: 'SCH-ROI-TFR', title: 'My family paid my fees', photo: 'money' },
  { id: 'SCH-ROI-UVERSITY', title: 'I’m 23 or older, on my first degree', photo: 'mature' },
]

export function Situations({ schemes }: { schemes: ListedScheme[] }) {
  const heading = useId()
  const listed = new Map(schemes.map((scheme) => [scheme.id, scheme]))
  const shown = SITUATIONS.flatMap(({ id, ...situation }) => {
    const scheme = listed.get(id) // only what's published
    return scheme ? [{ ...situation, scheme }] : []
  })
  if (shown.length === 0) return null

  return (
    <section aria-labelledby={heading} className="section">
      <div className="section-head">
        <h2 id={heading}>Does any of this sound like you?</h2>
        <p>
          Everyone’s situation is different. If one of these is yours, there may be help you haven’t
          heard about yet.
        </p>
      </div>
      <ul
        role="list"
        className={`${styles.situations} ${shown.length === SITUATIONS.length ? styles.all : ''}`}
      >
        {shown.map(({ scheme, title, photo }) => (
          <Notched
            key={scheme.id}
            as="li"
            surface="glacier"
            className={photo === 'map' ? styles.mapped : undefined}
            behind={photo === 'map' ? <Route /> : <Photo name={photo} className={styles.melt} />}
          >
            <div className={styles.caption}>
              <h3>
                <Link to={`/schemes/${scheme.id}`}>{title}</Link>
              </h3>
              <p>{headline(scheme)}</p>
            </div>
            <span className="corner-bottom" aria-hidden="true">
              <span className="go">
                <Icon sign="arrow" />
              </span>
            </span>
          </Notched>
        ))}
      </ul>
    </section>
  )
}

/** The island, with a dotted line from the North to Dublin. */
function Route() {
  return (
    <span className={styles.map}>
      <Island lit="both" className={styles.island} />
      <svg viewBox="0 0 76 98" className={styles.route}>
        <path d="M52 22Q66 36 57 50" />
        <circle cx="52" cy="22" r="2.6" />
        <circle cx="57" cy="50" r="2.6" />
      </svg>
    </span>
  )
}
