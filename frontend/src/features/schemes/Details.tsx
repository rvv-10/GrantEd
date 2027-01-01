import type { ReactNode } from 'react'
import { Link } from 'react-router'
import { Icon } from '../../components/Icon'
import { Source } from '../../components/Source'
import type { SchemeDetail, Version } from '../../services/api'
import { date, windowWords } from '../../words'
import styles from './Scheme.module.css'

type Props = { scheme: SchemeDetail; version: Version }

/** Everything that isn't needed at first: all the dates, then the official words for each fact. */
export function Details({ scheme: { relationships, versions }, version }: Props) {
  const { windows, facts } = version
  const notes = [version.closes_rule, version.apply_early_note]
  // The words behind each requirement are with that requirement.
  const others = facts.filter(({ fact }) => !fact.startsWith('rule.'))
  return (
    <>
      <details className="fold">
        <summary>
          Read the detail <Icon sign="down" size={22} />
        </summary>
        <dl className={styles.details}>
          <Item title="Dates">
            {windows.map((window) => (
              <p key={window.applies_to}>
                {window.applies_to}: <strong>{windowWords(window)}</strong>
                {window.status === 'open' && window.opens_on && (
                  <small>Opened on {date(window.opens_on)}</small>
                )}
              </p>
            ))}
            {notes.map((note) => note && <p key={note}>{note}</p>)}
          </Item>
          {/* The main year's is under "Next steps". Another year can have its own way to apply. */}
          {version.year !== versions[0].year && version.application_method && (
            <Item title="How to apply">{version.application_method}</Item>
          )}
          {version.late_applications && (
            <Item title="Applying late">{version.late_applications}</Item>
          )}
          {version.other_funding_note && (
            <Item title="If you get other support">{version.other_funding_note}</Item>
          )}
          {relationships.length > 0 && (
            <Item title="With other schemes">
              {relationships.map((link) => (
                <p key={link.note}>
                  {link.note}
                  {link.related_scheme_id && (
                    <>
                      {' '}
                      See{' '}
                      <Link to={`/schemes/${link.related_scheme_id}`}>
                        {link.related_scheme_name}
                      </Link>
                      .
                    </>
                  )}
                </p>
              ))}
            </Item>
          )}
        </dl>
      </details>
      <details className="fold">
        <summary>
          <span>
            In the official words
            <small>The amounts, the dates and how to apply</small>
          </span>
          <Icon sign="down" size={22} />
        </summary>
        <div className={styles.official}>
          {[...others, ...relationships].map((item, position) => (
            <Source key={position} of={item} withQuote />
          ))}
        </div>
      </details>
    </>
  )
}

function Item({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div>
      <dt>{title}</dt>
      <dd>{children}</dd>
    </div>
  )
}
