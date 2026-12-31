import { Link } from 'react-router'
import { Contact } from '../components/Contact'
import { Coverage } from '../components/Coverage'
import { Icon, KindIcon } from '../components/Icon'
import { Mark, type Outcome } from '../components/Mark'
import { PageHeading } from '../components/PageHeading'
import { Photo } from '../components/Photo'
import { StartPanel } from '../components/StartPanel'
import { KINDS, OPEN_KINDS } from '../kinds'
import styles from './HowItWorksPage.module.css'
import { ASKED, NEXT_STEPS, OUTCOMES, PROMISES, QUESTIONS, RENT_RULE } from './howItWorks'

export function HowItWorksPage() {
  return (
    <div className="airy">
      <section className={`panel petrol ${styles.top}`}>
        <Photo name="family-dark" className={styles.photo} first />
        <div>
          <PageHeading title="How it works" />
          <p>
            You tell us a little about yourself. We check it against the rules of every scheme we
            have, then show you what could fit, why, and where to apply.
          </p>
        </div>
      </section>

      <ThreeSteps />

      <section className="section">
        <div className="section-head">
          <h2>What we’ll ask you</h2>
          <p>
            You’ll know most of it already. If you’re not sure about something, say so and keep
            going.
          </p>
        </div>
        <div className={styles.columns}>
          <dl className={`panel frost ${styles.asked}`}>
            {ASKED.map(({ what, why }) => (
              <div key={what}>
                <dt>{what}</dt>
                <dd>{why}</dd>
              </div>
            ))}
          </dl>
          <ul role="list" className={`panel pane ${styles.promises}`}>
            {PROMISES.map(({ sign, text }) => (
              <li key={text}>
                <Icon sign={sign} size={24} />
                {text}
              </li>
            ))}
          </ul>
        </div>
      </section>

      <Matching />

      <section className="section">
        <h2>More than just grants</h2>
        <ul role="list" className={`panel frost ${styles.kinds}`}>
          {OPEN_KINDS.map((kind) => (
            <li key={kind}>
              <Link to={`/schemes?type=${KINDS[kind].slug}`}>
                <KindIcon kind={kind} />
                <span>
                  <b>{KINDS[kind].name}</b> <span className="muted">{KINDS[kind].about}</span>
                </span>
                <Icon sign="arrow" size={18} />
              </Link>
            </li>
          ))}
        </ul>
      </section>

      <section className="section">
        <div className="section-head">
          <h2>What to do with your results</h2>
          <p>Seeing a list is the easy part. Here’s how to turn it into an application.</p>
        </div>
        <ol role="list" className={`panel frost ${styles.next}`}>
          {NEXT_STEPS.map(({ title, text }) => (
            <li key={title}>
              <h3>{title}</h3>
              <p className="muted">{text}</p>
            </li>
          ))}
        </ol>
      </section>

      <section className="section">
        <h2>Questions you might have</h2>
        <div className={`panel pane ${styles.questions}`}>
          {QUESTIONS.map(({ title, text }) => (
            <Question key={title} title={title}>
              <p>{text}</p>
            </Question>
          ))}
          <Question title="Who do I tell if something’s wrong?">
            <p>
              Write to <Contact />. That could be a mistake about a scheme, or something on the site
              that you can’t read, reach or use. We’re not a helpline, so for your own application,
              ask your college or the provider.
            </p>
          </Question>
          <Question title="What’s in GrantEd so far?">
            <Coverage />
          </Question>
        </div>
      </section>

      <StartPanel title="Ready when you are." photo="campus-dark" />
    </div>
  )
}

function Question({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <details>
      <summary>
        {title}
        <Icon sign="down" size={22} />
      </summary>
      <div>{children}</div>
    </details>
  )
}

/** The pictures in the three steps are examples, so a screen reader skips them. */
function ThreeSteps() {
  return (
    <section className="section">
      <h2>Three steps</h2>
      <ol role="list" className={styles.steps}>
        <li className="panel frost">
          <div>
            <h3>Answer</h3>
            <p className="muted">A few short questions, at your own pace.</p>
          </div>
          <div className={styles.tiles} aria-hidden="true">
            <span className={styles.chosen}>
              I pay the rent <Icon sign="yes" />
            </span>
            <span>A parent pays it</span>
            <span>I don’t rent</span>
          </div>
        </li>
        <li className="panel petrol">
          <div>
            <h3>Watch it narrow</h3>
            <p className="muted">What can’t fit drops away.</p>
          </div>
          <div className={styles.narrowing} aria-hidden="true">
            <p>
              16<span>to</span>9
            </p>
            <div>
              {Array.from({ length: 16 }, (_, i) => (
                <i key={i} className={i < 9 ? undefined : styles.gone} />
              ))}
            </div>
          </div>
        </li>
        <li className="panel glacier">
          <div>
            <h3>Apply at the source</h3>
            <p className="muted">We link you to the official page.</p>
          </div>
          <p className={styles.address} aria-hidden="true">
            <Icon sign="lock" /> revenue.ie
          </p>
        </li>
      </ol>
    </section>
  )
}

function Matching() {
  return (
    <section className="section">
      <div className="section-head">
        <h2>How we match you</h2>
        <p>
          Every scheme has its own rules. We check your answers against them, one by one, and tell
          you where you stand with each scheme.
        </p>
      </div>
      <ul role="list" className={styles.outcomes}>
        {OUTCOMES.map(
          ({ outcome, title, text }: { outcome: Outcome; title: string; text: string }) => (
            <li key={title} className="panel frost">
              <Mark outcome={outcome} className={styles.mark} />
              <h3>{title}</h3>
              <p className="muted">{text}</p>
            </li>
          ),
        )}
      </ul>
      <div className={styles.columns}>
        <div className={`panel frost ${styles.source}`}>
          <h3>Every reason has a source</h3>
          <p className={styles.reason}>
            <Mark outcome="yes" />
            {RENT_RULE.reason}
          </p>
          <blockquote>
            {RENT_RULE.quote}
            <cite>{RENT_RULE.source}</cite>
          </blockquote>
          <p className="muted">
            Fixed rules decide, not AI. An AI assistant wrote each scheme’s page from the official
            ones, and checked it against them twice. It isn’t the provider.
          </p>
        </div>
        <div className={`panel glacier ${styles.skipping}`}>
          <Icon sign="skip" size={34} />
          <div>
            <h3>Skipping never counts against you</h3>
            <p className="muted">
              If you leave a question out, we don’t guess. The scheme stays as a maybe, and we tell
              you what’s left to check.
            </p>
          </div>
        </div>
      </div>
    </section>
  )
}
