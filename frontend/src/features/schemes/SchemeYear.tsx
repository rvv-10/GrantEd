import { Outside } from '../../components/Outside'
import { Source } from '../../components/Source'
import type { Fact, SchemeDetail, Version } from '../../services/api'
import { amountWords, date, windowWords } from '../../words'
import { Requirements } from './Requirements'
import styles from './Schemes.module.css'

type Props = { version: Version; basis: SchemeDetail['year_basis']; withQuotes: boolean }

/** One year of a scheme. Every recorded quote is under something here: none is left out. */
export function SchemeYear({ version, basis, withQuotes }: Props) {
  const { facts, amounts, windows, rules } = version
  const quotes = (chosen: Fact[]) =>
    withQuotes && chosen.map((fact) => <Source key={fact.fact} of={fact} withQuote />)

  // Each amount and window carries its own quotes. The rest go with their section.
  const amountKeys = amounts.map((item) => `amount.${item.component}.${item.effective_from}`)
  const windowKeys = windows.map((item) => `window.${item.applies_to}`)
  const own = [...amountKeys, ...windowKeys]
  const about = (key: string) =>
    facts.filter(({ fact }) => fact === key || fact.startsWith(`${key}.`))
  const isRule = ({ fact }: Fact) => fact.startsWith('rule.')
  const isApplying = ({ fact }: Fact) => /^application\.(method|url|required_documents)/.test(fact)
  const isFunding = ({ fact }: Fact) => fact.startsWith('application.other_funding_note')
  const isDate = (fact: Fact) =>
    /^(window|application)/.test(fact.fact) && !isApplying(fact) && !isFunding(fact)
  const isAmount = ({ fact }: Fact) => fact.startsWith('amount')
  const loose = facts.filter((fact) => !own.some((key) => about(key).includes(fact)))
  const others = loose.filter(
    (fact) => ![isRule, isApplying, isFunding, isDate, isAmount].some((is) => is(fact)),
  )
  const notes = [version.closes_rule, version.late_applications, version.apply_early_note]

  return (
    <section aria-labelledby={version.year} className={styles.year}>
      <h2 id={version.year}>
        {basis === 'tax_year' ? 'Tax year' : 'Academic year'} {version.year}
      </h2>

      <h3>Who can get it</h3>
      {rules.map(({ claimant, rule }) => (
        <div key={claimant}>
          {rules.length > 1 && (
            <h4>{claimant === 'parent' ? 'If a parent claims it' : 'If you claim it yourself'}</h4>
          )}
          <Requirements of={rule} facts={facts} withQuotes={withQuotes} />
        </div>
      ))}

      <h3>What it’s worth</h3>
      {amounts.length === 0 && <p>{version.amounts_note ?? 'No amount is given.'}</p>}
      <ul className={styles.points}>
        {amounts.map((amount, position) => (
          <li key={amountKeys[position]}>
            {amount.component}: <strong>{amountWords(amount)}</strong>
            {amount.benefit_type === 'loan' && ', to pay back'}
            {amount.calculation_note && (
              <span className={styles.note}>{amount.calculation_note}</span>
            )}
            {quotes(about(amountKeys[position]))}
          </li>
        ))}
      </ul>
      {quotes(loose.filter(isAmount))}

      <h3>When to apply</h3>
      <ul className={styles.points}>
        {windows.map((window, position) => (
          <li key={window.applies_to}>
            {window.applies_to}: <strong>{windowWords(window)}</strong>
            {window.status === 'open' && window.opens_on && (
              <span className={styles.note}>Opened on {date(window.opens_on)}</span>
            )}
            {quotes(about(windowKeys[position]))}
          </li>
        ))}
      </ul>
      {notes.map((note) => note && <p key={note}>{note}</p>)}
      {quotes(loose.filter(isDate))}

      <h3>How to apply</h3>
      <p>{version.application_method ?? 'Not given. Check with the provider.'}</p>
      {version.required_documents && <p>{version.required_documents}</p>}
      <p>
        <Outside to={version.application_url}>Where to apply for {version.year}</Outside>
      </p>
      {quotes(loose.filter(isApplying))}

      {version.other_funding_note && (
        <>
          <h3>If you get other support</h3>
          <p>{version.other_funding_note}</p>
          {quotes(loose.filter(isFunding))}
        </>
      )}

      {withQuotes && others.length > 0 && (
        <>
          <h3>What it is</h3>
          {quotes(others)}
        </>
      )}
      <p className={styles.soft}>
        An AI assistant (Claude) checked this against the official pages on{' '}
        {date(version.verified_on)}.
      </p>
    </section>
  )
}
