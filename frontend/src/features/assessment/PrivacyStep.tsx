import { Link } from 'react-router'
import { Icon } from '../../components/Icon'
import { PageHeading } from '../../components/PageHeading'
import styles from './PrivacyStep.module.css'

const POINTS = [
  {
    sign: 'card',
    title: 'What we ask',
    text: 'About your course, home, citizenship, rent and your family’s income, because the rules depend on them. Never your name, PPS number or bank details.',
  },
  {
    sign: 'shield',
    title: 'Where your answers go',
    text: 'To our server, which checks them against the rules and forgets them. They stay in this tab until you close it. We have no copy, so nobody here can look you up.',
  },
  {
    sign: 'skip',
    title: 'What’s up to you',
    text: 'Skip anything you like. One question is about disability, and it asks for your OK first.',
  },
  {
    sign: 'desk',
    title: 'What you get',
    text: 'A guide to what might fit, not an official decision. Only the provider can decide, so check with them before you count on it.',
  },
] as const

/** The first screen of the questions. Pressing the button isn't consent, and nothing here says so. */
export function PrivacyStep({ hasAnswers, onStart }: { hasAnswers: boolean; onStart: () => void }) {
  return (
    <div className={styles.step}>
      <PageHeading title="Before you start" />
      <ul role="list">
        {POINTS.map(({ sign, title, text }) => (
          <li key={title}>
            <Icon sign={sign} size={26} />
            <div>
              <h2>{title}</h2>
              <p>{text}</p>
            </div>
          </li>
        ))}
      </ul>
      <div className={styles.go}>
        <button type="button" className="button large" onClick={onStart}>
          I understand, {hasAnswers ? 'carry on' : 'start'} <Icon sign="arrow" />
        </button>
        <p>
          Want the detail? Read the <Link to="/privacy">full privacy notice</Link>.
        </p>
      </div>
    </div>
  )
}
