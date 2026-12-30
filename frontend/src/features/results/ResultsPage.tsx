import type { ReactNode } from 'react'
import { Link } from 'react-router'
import { Icon, KindIcon } from '../../components/Icon'
import { Outside } from '../../components/Outside'
import { PageHeading } from '../../components/PageHeading'
import { Photo } from '../../components/Photo'
import { kindOf } from '../../kinds'
import type { Assessment } from '../../services/api'
import { capital, count, date, headline, today } from '../../words'
import { useProgress } from '../assessment/AssessmentProvider'
import { remaining } from '../assessment/steps'
import { FundingYear } from '../calendar/FundingYear'
import { applyFilters, NO_FILTERS } from '../schemes/filters'
import { useFilters } from '../schemes/FiltersProvider'
import { useSaved } from '../schemes/SavedProvider'
import { SchemeLink } from '../schemes/SchemeCard'
import { SchemeFilters } from '../schemes/SchemeFilters'
import { SchemeGroups } from '../schemes/SchemeGroups'
import { Fit } from './Fit'
import { findSchemes, forCalendar, whatDoesNotFit, type Fit as FitName, type Found } from './found'
import styles from './Results.module.css'

/** What the API made of the answers. Like the answers, it's only in this tab's memory. */
export function ResultsPage() {
  const [{ steps, results }] = useProgress()
  if (results) return <Results assessment={results} />
  return (
    <section className={`panel petrol ${styles.top} ${styles.alone}`}>
      <Photo name="mature-dark" className={styles.photo} first />
      <PageHeading title="No results to show yet" />
      <p className={styles.lead}>
        Your results are worked out from your answers. GrantEd doesn’t store either, so reloading
        the page or changing an answer clears them.
      </p>
      <Link to="/assessment" className="button lime">
        {steps.length > 0 ? 'Go back to your answers' : 'See what fits you'}
      </Link>
    </section>
  )
}

function Results({ assessment }: { assessment: Assessment }) {
  const [{ steps, questions }] = useProgress()
  const [filters, setFilters] = useFilters('results')
  const { saved } = useSaved()

  const all = findSchemes(assessment, today())
  const left = remaining(steps, questions ?? []).length
  const fitting = those(all, 'likely', 'could', 'open')
  const calendar = forCalendar(fitting)
  const shown = applyFilters(all, filters, saved)
  const fits = those(shown, 'likely', 'could', 'open')

  return (
    <>
      <div className={styles.head}>
        <Top all={all} left={left} isAlone={fitting.length === 0} />
        <FundingYear
          title="Your year"
          schemes={calendar.map(({ scheme, best }) => ({ ...scheme, windows: best.windows }))}
          surface="frost"
          narrow
          className={styles.year}
        />
      </div>
      {assessment.results.some(({ published }) => !published) && (
        <p className="preview">
          <strong>Preview:</strong> some of these schemes aren’t published yet.
        </p>
      )}
      {all.length > 0 && (
        <SchemeFilters
          schemes={all.map(({ scheme }) => scheme)}
          filters={filters}
          onChange={setFilters}
          isShort
        />
      )}
      {/* A screen reader reads this out when it changes, but only once the current word is done. */}
      <p aria-live="polite" className="visually-hidden">
        Showing {shown.length} of {all.length}.
      </p>
      {all.length > 0 && shown.length === 0 && (
        <div className={`panel pane ${styles.none}`}>
          <p>
            {filters.onlySaved && saved.size === 0
              ? 'Nothing saved yet. What you save lasts until you close this tab.'
              : 'None of your results match that.'}
          </p>
          <button type="button" className="button" onClick={() => setFilters(NO_FILTERS)}>
            Clear filters
          </button>
        </div>
      )}
      {fits.length > 0 && (
        <SchemeGroups placed={fits} isInOrder={filters.sort !== 'soonest'} inside={showFit} />
      )}
      <NearlyFitting shown={shown} />
      <Didnt shown={those(shown, 'no')} />
      <AskYourCollege page={assessment.money_page} />
      <p className={styles.note}>
        {assessment.elsewhere > 0 && (
          <>
            We left out {assessment.elsewhere}{' '}
            {assessment.elsewhere === 1 ? 'scheme that’s' : 'schemes that are'} only for students at
            other colleges.{' '}
          </>
        )}
        {assessment.notice} Worked out on {date(assessment.as_of)}.
      </p>
    </>
  )
}

const showFit = (found: Found) => <Fit of={found} />

function those(found: Found[], ...fits: FitName[]): Found[] {
  return found.filter(({ fit }) => fits.includes(fit))
}

/** The first thing to know: how many are worth acting on today, and which ones. */
function Top({ all, left, isAlone }: { all: Found[]; left: number; isAlone: boolean }) {
  const now = applyFilters(
    all.filter(({ standing }) => standing.state === 'now'),
    { ...NO_FILTERS, sort: 'closing' },
  )
  const ready = [...those(now, 'likely'), ...those(now, 'could')]
  const maybe = those(now, 'open')
  const first = (ready.length > 0 ? ready : maybe).slice(0, 3)
  const words =
    ready.length > 0
      ? `${capital(count(ready.length))} to act on now`
      : maybe.length > 0
        ? `${capital(count(maybe.length))} could fit so far`
        : isAlone
          ? 'No match this time'
          : 'Nothing is open right now'
  return (
    <section className={`panel petrol ${styles.top} ${isAlone ? styles.alone : ''}`}>
      <Photo name="mature-dark" className={styles.photo} first />
      <PageHeading title={left > 0 ? 'Your results so far' : 'Your results'}>{words}</PageHeading>
      <p className={styles.meta}>
        {left > 0 && `Up to ${count(left)} ${left === 1 ? 'question' : 'questions'} left. `}
        <Link to="/assessment">{left > 0 ? 'Answer more questions' : 'Change answers'}</Link>
      </p>
      {isAlone && (
        <p className={styles.lead}>
          None of the schemes GrantEd checks match your answers. That doesn’t mean there’s nothing
          for you, because GrantEd doesn’t cover everything. Start with your college, below.
        </p>
      )}
      {first.length > 0 && (
        <ul role="list" className={styles.todo}>
          {first.map(({ scheme, standing }) => (
            <li key={scheme.id}>
              <KindIcon kind={kindOf(scheme)} />
              <div>
                <SchemeLink scheme={scheme} />
                <p>{[standing.first, standing.second].filter(Boolean).join('. ')}</p>
              </div>
              <strong>{headline(scheme)}</strong>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}

/** One thing in the way, and someone who can still say yes. */
function NearlyFitting({ shown }: { shown: Found[] }) {
  const over = those(shown, 'over')
  const exceptions = those(shown, 'exception')
  return (
    <>
      {over.length > 0 && (
        <section aria-labelledby="over" className={`panel pane ${styles.nearly}`}>
          <h2 id="over">Over the income limit</h2>
          <p className="muted">
            Everything else fits. If you’re only just over, ask the provider before you give up on
            it.
          </p>
          <Reasons of={over} />
        </section>
      )}
      {exceptions.length > 0 && (
        <Fold
          title="Only if an exception applies"
          about={exceptions.map(({ scheme }) => scheme.name).join(', ')}
        >
          <p className="muted">
            Something you said doesn’t fit, but these schemes make exceptions. The provider decides.
          </p>
          <Reasons of={exceptions} />
        </Fold>
      )}
    </>
  )
}

function Didnt({ shown }: { shown: Found[] }) {
  if (shown.length === 0) return null
  return (
    <Fold title={`${capital(count(shown.length))} didn’t match`}>
      <Reasons of={shown} />
    </Fold>
  )
}

function Fold({ title, about, children }: { title: string; about?: string; children: ReactNode }) {
  return (
    <details className={`panel pane fold ${styles.fold}`}>
      <summary>
        <span>
          {title}
          {about && <small>{about}</small>}
        </span>
        <Icon sign="down" size={24} />
      </summary>
      {children}
    </details>
  )
}

/** Each scheme with what stands in the way. The official words are on its own page. */
function Reasons({ of: found }: { of: Found[] }) {
  return (
    <ul role="list" className={styles.reasons}>
      {found.map((item) => (
        <li key={item.scheme.id}>
          <KindIcon kind={kindOf(item.scheme)} />
          <h3>
            <SchemeLink scheme={item.scheme} />
          </h3>
          <div>
            {whatDoesNotFit(item).map(({ who, words }) => (
              <p key={words}>
                What doesn’t fit{who === 'parent' && ' if your parent claims'}: {words}
              </p>
            ))}
            {item.fit === 'exception' &&
              item.best.checks
                .filter(({ kind }) => kind === 'exception')
                .map(({ id, plain_english }) => (
                  <p key={id}>Possible exception: {plain_english}</p>
                ))}
          </div>
        </li>
      ))}
    </ul>
  )
}

function AskYourCollege({ page }: { page: Assessment['money_page'] }) {
  return (
    <section aria-labelledby="ask" className={`panel frost ${styles.ask}`}>
      <div>
        <h2 id="ask">Stuck? Ask your college</h2>
        <p>
          The access office or student services is the place to ask about money, and about funds
          that aren’t listed here. It’s what they’re there for, so don’t be shy.
        </p>
      </div>
      {page && (
        <Outside to={page.url} className="button">
          {page.college}’s page on money <Icon sign="out" size={18} />
        </Outside>
      )}
    </section>
  )
}
