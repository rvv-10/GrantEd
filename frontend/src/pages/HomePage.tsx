import { Link } from 'react-router'
import { PageHeading } from '../components/PageHeading'
import styles from './HomePage.module.css'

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
          Grants, loans, tax credits, hardship funds, bursaries and scholarships for college
          students in the Republic of Ireland and Northern Ireland, explained in plain English.
        </p>
        <div className={styles.actions}>
          <Link to="/assessment" className="button">
            Start your assessment
          </Link>
          <Link to="/schemes">Browse the schemes</Link>
        </div>
      </div>

      <section aria-labelledby="promises">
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
    </>
  )
}
