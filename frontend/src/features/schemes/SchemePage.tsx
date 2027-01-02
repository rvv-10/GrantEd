import { Fragment } from 'react'
import { Link, useLoaderData, useLocation } from 'react-router'
import { Contact } from '../../components/Contact'
import { Icon, KindIcon } from '../../components/Icon'
import { Island } from '../../components/Island'
import { Notched } from '../../components/Notched'
import { Outside } from '../../components/Outside'
import { PageHeading } from '../../components/PageHeading'
import { Photo, type PhotoName } from '../../components/Photo'
import { kindOf, KINDS, type Kind } from '../../kinds'
import type { Result, SchemeDetail, Version } from '../../services/api'
import { date, headline, smallPrint, standing, today } from '../../words'
import { useProgress } from '../assessment/AssessmentProvider'
import { DateRibbon } from './DateRibbon'
import { Details } from './Details'
import { HowItFits } from './HowItFits'
import { Payments } from './Payments'
import { Requirements } from './Requirements'
import { SaveButton } from './SavedProvider'
import styles from './Scheme.module.css'

/** One scheme in full: who it's for, what it's worth, how to apply and where it all comes from. */
export function SchemePage() {
  const scheme = useLoaderData<SchemeDetail>()
  const { state } = useLocation()
  const [main, ...others] = scheme.versions
  const [{ results }] = useProgress()
  const from: string = state?.from ?? '/results'
  const back = from.startsWith('/results') && !results ? '/schemes' : from // reloading clears them
  const valued = { ...scheme, amounts: main.amounts }

  return (
    <article>
      <Link to={back} className={styles.back}>
        <Icon sign="back" /> {back.startsWith('/results') ? 'My results' : 'All schemes'}
      </Link>
      {!scheme.published && (
        <p className={`preview ${styles.preview}`}>
          <strong>Preview:</strong> this scheme isn’t published yet.
        </p>
      )}
      <div className={styles.grid}>
        <Notched
          as="section"
          surface="petrol"
          className={styles.top}
          behind={<Picture scheme={scheme} />}
        >
          <div className={styles.words}>
            <p className={styles.kind}>
              <KindIcon kind={kindOf(scheme)} />
              <span>
                {KINDS[kindOf(scheme)].one}
                <small>{scheme.provider}</small>
              </span>
            </p>
            <PageHeading title={scheme.name} />
            <p className={styles.about}>{scheme.description}</p>
            <p className={styles.amount}>
              {headline(valued)}
              <small>{smallPrint(valued)}</small>
            </p>
          </div>
          <span className="corner-top">
            <span className={styles.save}>
              <SaveButton scheme={scheme} />
            </span>
          </span>
        </Notched>
        <NextSteps scheme={scheme} version={main} />
        <Year scheme={scheme} version={main} />
      </div>
      {others.map((version) => (
        <section key={version.year} aria-label={yearName(scheme, version)}>
          <h2 className={styles.other}>{yearName(scheme, version)}</h2>
          <div className={styles.grid}>
            <Year scheme={scheme} version={version} />
          </div>
        </section>
      ))}
      <p className={`muted ${styles.report}`}>
        Something here wrong or out of date? Tell us at{' '}
        <Contact about={`Mistake: ${scheme.name}`} />, and we’ll check it. Please leave out anything
        private.
      </p>
    </article>
  )
}

function yearName({ year_basis }: SchemeDetail, { year }: Version): string {
  return `${year_basis === 'tax_year' ? 'Tax year' : 'Academic year'} ${year}`
}

type YearProps = { scheme: SchemeDetail; version: Version }

/** What there is to do, and the way to the official site. */
function NextSteps({ scheme, version }: YearProps) {
  const now = today()
  const { state, first, second } = standing({ ...scheme, windows: version.windows }, version.year)
  const closed = version.late_applications ?? 'This year’s round is over.'
  const { hostname } = new URL(version.application_url)
  return (
    <section className={`panel glacier ${styles.next}`}>
      <h2 className="visually-hidden">Next steps</h2>
      <p className={styles.when}>
        {first}
        <small>{state === 'closed' ? closed : second}</small>
      </p>
      <DateRibbon windows={version.windows} now={now} />
      <h3>How to apply</h3>
      <p>{version.application_method ?? 'Not given. Check with the provider.'}</p>
      {version.required_documents && (
        <>
          <h3>{state === 'closed' ? 'It asks for' : 'Have ready'}</h3>
          <p>{version.required_documents}</p>
        </>
      )}
      <Outside to={version.application_url} className="button">
        Go to {hostname.replace(/^www\./, '')} <Icon sign="out" size={18} />
      </Outside>
    </section>
  )
}

function Year({ scheme, version }: YearProps) {
  const { rules, facts } = version
  const [{ results }] = useProgress()
  const mine = (results?.results ?? []).filter(
    (result) => result.scheme_id === scheme.id && result.year === version.year,
  )
  const resultFor = (claimant: Result['claimant']) =>
    mine.find((result) => result.claimant === claimant)
  // With two years on the page, a screen reader lists each part twice, so its name says which.
  const year = yearName(scheme, version)
  return (
    <>
      <section aria-label={`Who can get it, ${year}`} className={`panel frost ${styles.who}`}>
        <h2>Who can get it</h2>
        <p className="muted">{year}. Open one to see the official words.</p>
        {rules.map(({ claimant, rule }) => (
          <Fragment key={claimant}>
            {rules.length > 1 && (
              <h3>
                {claimant === 'parent' ? 'If a parent claims it' : 'If you claim it yourself'}
              </h3>
            )}
            <HowItFits result={resultFor(claimant)} />
            <Requirements of={rule} facts={facts} marks={resultFor(claimant)?.lines} />
          </Fragment>
        ))}
      </section>
      <div className={styles.side}>
        <section aria-label={`What it pays, ${year}`} className={`panel frost ${styles.what}`}>
          <h2>What it pays</h2>
          <Payments scheme={scheme} version={version} />
        </section>
        <section aria-label={`More about it, ${year}`} className={`panel pane ${styles.folds}`}>
          <Details scheme={scheme} version={version} />
          <Sources scheme={scheme} version={version} />
        </section>
      </div>
    </>
  )
}

function Sources({ scheme: { sources, official_url }, version }: YearProps) {
  return (
    <details className="fold">
      <summary>
        <span>
          {sources.length} official {sources.length === 1 ? 'page' : 'pages'}
          <small>
            An AI assistant (Claude) wrote this from them, and checked it on{' '}
            {date(version.verified_on)}
          </small>
        </span>
        <Icon sign="down" size={22} />
      </summary>
      <ul role="list" className={styles.sources}>
        {!sources.some(({ url }) => url === official_url) && (
          <li>
            <Outside to={official_url}>The provider’s page</Outside>
          </li>
        )}
        {sources.map((source) => (
          <li key={source.id}>
            <Outside to={source.url}>{source.title}</Outside>
            {source.last_checked_on && (
              <small>Last checked on {date(source.last_checked_on)}</small>
            )}
          </li>
        ))}
      </ul>
    </details>
  )
}

const PHOTO_OF: Record<Exclude<Kind, 'loan'>, PhotoName> = {
  grant: 'deadline-dark',
  award: 'mature-dark',
  fund: 'family-dark',
  support: 'support-dark',
  tax: 'money-dark',
}

/** Student Finance NI's loans have a map. Everything else has the photo of its kind. */
function Picture({ scheme }: { scheme: SchemeDetail }) {
  const kind = kindOf(scheme)
  if (kind === 'loan') {
    // The one loan for studying on the other side of the border.
    const lit = scheme.id === 'SCH-NI-SCL' ? 'both' : scheme.jurisdiction
    return (
      <span className={styles.map}>
        <Island lit={lit} />
      </span>
    )
  }
  const isAboutRent = scheme.id === 'SCH-ROI-RTC' || scheme.category === 'accommodation'
  return <Photo name={isAboutRent ? 'rent-dark' : PHOTO_OF[kind]} className={styles.photo} first />
}
