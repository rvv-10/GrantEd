import { Link, useLoaderData } from 'react-router'
import { Icon } from '../components/Icon'
import { Notched } from '../components/Notched'
import { PageHeading } from '../components/PageHeading'
import { Photo } from '../components/Photo'
import { StartPanel } from '../components/StartPanel'
import { FundingYear } from '../features/calendar/FundingYear'
import type { ListedScheme } from '../services/api'
import { Glance } from './Glance'
import styles from './HomePage.module.css'
import { Situations } from './Situations'

export function HomePage() {
  const schemes = useLoaderData<ListedScheme[]>()
  // One college's own awards are in the list. The home page is for everyone, so it leaves them out.
  const national = schemes.filter(({ may_fit }) => may_fit.college.length > 1)

  return (
    <div className="airy">
      <div className={styles.stage}>
        <Notched
          as="section"
          surface="petrol"
          className={styles.hero}
          behind={<Photo name="hero-dark" className={styles.photo} first />}
          around="header nav"
        >
          <div data-hero className={styles.words}>
            <div className={styles.title}>
              <PageHeading title="Student financial support in Ireland">
                <span>See what support </span>
                <span>
                  <em>fits you</em>, and{' '}
                </span>
                <span>what to do next.</span>
              </PageHeading>
            </div>
            <p className={styles.lead}>
              College costs add up, and it’s hard to know what help is out there. Tell us a little
              about yourself, and we’ll show you what could fit and why.
            </p>
            <Link to="/assessment" className="button lime large">
              Find my support <Icon sign="arrow" />
            </Link>
            <p className={styles.fine}>
              Free, with no account. For students in the Republic and Northern Ireland.
            </p>
            <Link to="/how-it-works" className={styles.how}>
              See how it works
            </Link>
          </div>
        </Notched>
        <Glance schemes={national} />
      </div>

      <FundingYear
        title="The funding year"
        surface="petrol"
        schemes={national}
        className={styles.year}
      />
      <Situations schemes={schemes} />
      <StartPanel title="There’s support out there. Let’s find yours." photo="support-dark" />
    </div>
  )
}
