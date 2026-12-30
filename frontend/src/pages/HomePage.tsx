import { Link, useLoaderData } from 'react-router'
import { Coverage } from '../components/Coverage'
import { PageHeading } from '../components/PageHeading'
import type { ListedScheme } from '../services/api'
import styles from './HomePage.module.css'

/** Help that students often don't know about. Each line comes from the scheme's own record. */
const SITUATIONS = [
  {
    id: 'SCH-ROI-RTC',
    title: 'I pay rent',
    text: 'You or a parent may be able to get some Income Tax back.',
  },
  {
    id: 'SCH-ROI-SAF',
    title: 'I’ve run out of money',
    text: 'Colleges in the Republic run a fund for this. It can help with rent, food, books, travel and childcare.',
  },
  {
    id: 'SCH-NI-SCL',
    title: 'I’m from the North, studying in the Republic',
    text: 'Student Finance NI has a loan for the student contribution.',
  },
  {
    id: 'SCH-ROI-SUSI-MAINT',
    title: 'I missed the SUSI deadline',
    text: 'SUSI still takes some late applications, for example if your circumstances changed.',
  },
  {
    id: 'SCH-ROI-TFR',
    title: 'My family paid my fees',
    text: 'Whoever paid them may be able to claim some tax back.',
  },
  {
    id: 'SCH-ROI-UVERSITY',
    title: 'I’m 23 or older, starting my first degree',
    text: 'A charity called Uversity gives scholarships for this.',
  },
]

const PROMISES = [
  {
    title: 'Every rule comes with its source',
    text: 'See the official words behind each condition, amount and date, with a link to the page they came from.',
  },
  {
    title: '“We don’t know” is an answer',
    text: 'If something can’t be worked out, GrantEd says so and tells you who to ask. It never guesses a yes.',
  },
  {
    title: 'Nothing to sign up for',
    text: 'It’s free and has no accounts. GrantEd never asks for your PPS number, bank details or documents.',
  },
]

export function HomePage() {
  const schemes = useLoaderData<ListedScheme[]>()
  const names = new Map(schemes.map(({ id, name }) => [id, name]))
  const situations = SITUATIONS.filter(({ id }) => names.has(id)) // only what's published

  return (
    <>
      <div className={styles.hero}>
        <PageHeading title="Student financial support in Ireland">
          More than grants.{' '}
          <span className={styles.line}>
            <mark>Every bit</mark> of support.
          </span>
        </PageHeading>
        <p>
          College costs add up, and it’s hard to know what help is out there. Tell us a little about
          yourself, and we’ll show you what could fit and why. It’s for students in the Republic of
          Ireland and Northern Ireland.
        </p>
        <div className={styles.actions}>
          <Link to="/assessment" className="button">
            See what fits you
          </Link>
          <Link to="/schemes">Browse the schemes</Link>
        </div>
      </div>

      {situations.length > 0 && (
        <section aria-labelledby="situations" className={styles.section}>
          <h2 id="situations">Does any of this sound like you?</h2>
          <p>If one of these is yours, there may be help you haven’t heard about yet.</p>
          <ul role="list" className={styles.promises}>
            {situations.map(({ id, title, text }) => (
              <li key={id}>
                <h3>{title}</h3>
                <p>{text}</p>
                <Link to={`/schemes/${id}`}>{names.get(id)}</Link>
              </li>
            ))}
          </ul>
        </section>
      )}

      <section aria-labelledby="promises" className={styles.section}>
        <h2 id="promises">What you can count on</h2>
        {/* The role looks unneeded, but Safari ignores a list that has no bullets. */}
        <ul role="list" className={styles.promises}>
          {PROMISES.map(({ title, text }) => (
            <li key={title}>
              <h3>{title}</h3>
              <p>{text}</p>
            </li>
          ))}
        </ul>
      </section>

      <section aria-labelledby="coverage" className={styles.coverage}>
        <h2 id="coverage">What’s in GrantEd so far</h2>
        <Coverage />
      </section>
    </>
  )
}
