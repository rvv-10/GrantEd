import type { ReactNode } from 'react'
import { Link } from 'react-router'
import { Outside } from '../components/Outside'
import { PageHeading } from '../components/PageHeading'
import { Sheet } from '../components/Sheet'
import { Keeping } from '../features/assessment/Keeping'
import { DAYS_KEPT } from '../features/assessment/keeping'
import { CONTROLLER, NOTICE_DATE } from '../notice'
import { date } from '../words'
import styles from './PrivacyPage.module.css'

/**
 * The privacy notice (GDPR Articles 12 to 14). Every sentence here has to stay true of the code:
 * docs/security-and-privacy.md says what shows that. After a change, update NOTICE_DATE too.
 */
export function PrivacyPage() {
  return (
    <Sheet>
      <div className={styles.notice}>
        <PageHeading title="Privacy notice" />
        <p className={styles.lead}>
          We use your answers to work out which schemes could fit you. We don’t keep them, sell them
          or share them with colleges or SUSI. There are no accounts, adverts or trackers.
        </p>
        <p className="muted">Last changed on {date(NOTICE_DATE)}.</p>

        <section className={styles.yours}>
          <h2>Your answers right now</h2>
          <Keeping canDelete />
        </section>

        <Part title="Who’s responsible">
          <p>
            GrantEd is a student project, run by one person in the Republic of Ireland:{' '}
            {CONTROLLER.name ?? <Missing>name to be added before launch</Missing>}. In data
            protection law, they’re the controller. You can reach them at <Contact />.
          </p>
          <p>GrantEd isn’t part of any college, SUSI, Revenue or the Government.</p>
        </Part>

        <Part title="What we use, why, and for how long">
          <dl className={styles.uses}>
            <Use
              what="Your answers"
              why="Your course, college, home, age, citizenship, family, rent, housing support, tax and fees, your household’s income as a range, welfare payments, and whether you identify as female. We use them to pick your next question and to check the rules of each scheme."
              basis="Legitimate interests, GDPR Article 6(1)(f). Ours, and yours, is that students find the money that’s there for them."
              time="Our server uses them to reply, then forgets them. They’re never written to a database, a file or a log."
            />
            <Use
              what="Your answer about disability"
              why="Some funds are only for disabled students. We never ask what the disability is."
              basis="Your explicit consent, Articles 6(1)(a) and 9(2)(a). We ask for it beside the question. To take it back, choose “Prefer not to say” there, or delete your answers."
              time="The same, and it’s never saved in your browser either."
            />
            <Use
              what="Your IP address"
              why="Your browser sends it to every website. We need it to send the page back, and we count requests from each address so that nobody can overload the site."
              basis="Legitimate interests, Article 6(1)(f): keeping the site working and safe."
              time="Up to 10 seconds, in memory. We don’t log it."
            />
            <Use
              what="Messages you send us"
              why="Your email address and what you write, to reply and to fix mistakes."
              basis="Legitimate interests, Article 6(1)(f). For a request about your rights, it’s our legal duty, Article 6(1)(c)."
              time={
                <>
                  <Missing>to be confirmed before launch</Missing>. Please don’t send documents or
                  medical details. If you do, we’ll delete them.
                </>
              }
            />
          </dl>
          <p>
            You don’t have to answer anything. If you skip a question, we tell you what’s still
            unknown, and nothing else changes.
          </p>
        </Part>

        <Part title="What’s saved in your browser">
          <p>
            Your answers stay in the tab you’re using, so that reloading the page doesn’t lose them.
            Closing the tab clears them. If you reopen a closed tab, your browser may bring them
            back.
          </p>
          <p>
            If you choose “Save for later”, this browser keeps them for {DAYS_KEPT} days after your
            last change. That’s only if you ask. After that, they’re deleted the next time GrantEd
            is opened here. Anyone who uses the same browser could see them, so don’t save them on a
            shared computer.
          </p>
          <p>
            We also remember, in the same place, that you’ve seen the privacy step. That’s all. We
            use no cookies, analytics or trackers, which is why there’s no cookie banner.
          </p>
        </Part>

        <Part title="How we match you">
          <p>
            A computer checks your answers against each scheme’s published rules. In data protection
            law, that can count as profiling. No AI model sees your answers. The result goes only to
            you, and it isn’t a decision: the provider makes that, and never sees anything from us.
          </p>
          <p>
            We can be wrong, or out of date. Every reason links to an official page, so check there
            before you rely on it. If something looks wrong, tell us at <Contact />.
          </p>
        </Part>

        <Part title="Who else is involved">
          <p>
            <strong>Amazon Web Services</strong> will run our server, in Ireland, under a contract
            that only lets it act for us. It’s part of an American group. If anything had to be
            reached from outside the European Economic Area, its contract includes the European
            Commission’s standard clauses. <Missing>to be checked once the server exists</Missing>
          </p>
          <p>
            <strong>Our email provider</strong> holds the messages you send us.{' '}
            <Missing>provider to be added before launch</Missing>
          </p>
          <p>
            Nobody else gets anything from us. Links to other sites take you away from GrantEd, and
            their own privacy notices apply there.
          </p>
        </Part>

        <Part title="If you answer about other people">
          <p>
            Some questions are about your household, such as your parents’ income. We ask for a
            range or a number, and never who they are. Those answers are treated like the rest. If
            someone in your household wants to know what we do, show them this page.
          </p>
        </Part>

        <Part title="If you’re under 18">
          <p>
            You can use GrantEd. We treat everyone’s answers with the same care, whatever their age.
            In Ireland, you need to be 16 to agree by yourself to the question about disability, so
            skip it if you’re younger. You can still look through every scheme.
          </p>
        </Part>

        <Part title="You can object">
          <p>
            Where we rely on legitimate interests, you can object to it at any time. For your
            answers, just stop and delete them above: there’s nothing left with us. For anything
            else, write to <Contact />.
          </p>
        </Part>

        <Part title="Your other rights">
          <p>
            You can ask us for a copy of the personal data we hold about you, or ask us to correct
            it, delete it, limit how we use it, or, where the law gives you that right, give it to
            you in a form you can take elsewhere. You can also take back consent. It’s free, and
            we’ll answer within a month.
          </p>
          <p>
            We don’t keep your answers, so we can’t look them up, even if you ask. You can see,
            change and delete them yourself in <Link to="/assessment">your answers</Link>. What we
            could hold is a message you sent us.
          </p>
          <p>
            If you’re not happy with how we handle your data, you can complain to the{' '}
            <Outside to="https://www.dataprotection.ie/en/contact/how-contact-us">
              Data Protection Commission
            </Outside>
            , 6 Pembroke Row, Dublin 2, D02 X963. You don’t have to ask us first.
          </p>
        </Part>

        <Part title="If this changes">
          <p>
            We’ll change the date at the top, and show you the privacy step again before you go on
            with the questions. We won’t start keeping answers, or use them for something new,
            without telling you first.
          </p>
        </Part>
      </div>
    </Sheet>
  )
}

function Part({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section>
      <h2>{title}</h2>
      {children}
    </section>
  )
}

type UseProps = { what: string; why: string; basis: string; time: ReactNode }

function Use({ what, why, basis, time }: UseProps) {
  return (
    <div>
      <dt>{what}</dt>
      <dd>{why}</dd>
      <dd>
        <b>Legal basis:</b> {basis}
      </dd>
      <dd>
        <b>How long:</b> {time}
      </dd>
    </div>
  )
}

/** Something only the owner or the live server can settle. A test keeps the site unpublished. */
function Missing({ children }: { children: ReactNode }) {
  return <mark className={styles.missing}>[{children}]</mark>
}

function Contact() {
  if (!CONTROLLER.email) return <Missing>email address to be added before launch</Missing>
  return <a href={`mailto:${CONTROLLER.email}`}>{CONTROLLER.email}</a>
}
