import { Source } from '../../components/Source'
import type { Fact, Requirement, RuleGroup } from '../../services/api'
import styles from './Schemes.module.css'

const GROUPS: Record<RuleGroup['kind'], string> = {
  all: 'All of these:',
  any: 'At least one of these:',
  not: 'Not this:',
}
const KINDS: Record<Requirement['kind'], string> = {
  condition: '',
  check: 'For the provider to check: ',
  exception: 'Possible exception: ',
}

type Props = { of: RuleGroup | Requirement; facts: Fact[]; withQuotes: boolean }

/** The rule as nested lists: the same tree the engine judges, in plain English. */
export function Requirements({ of: node, facts, withQuotes }: Props) {
  if ('items' in node) {
    return (
      <>
        <p>{GROUPS[node.kind]}</p>
        <ul className={styles.points}>
          {node.items.map((item, position) => (
            // The rule never changes while the page is open, so a position is a safe key.
            <li key={position}>
              <Requirements of={item} facts={facts} withQuotes={withQuotes} />
            </li>
          ))}
        </ul>
      </>
    )
  }
  const more = facts.filter(({ fact }) => fact.startsWith(`rule.${node.id}.`))
  return (
    <>
      {KINDS[node.kind] && <strong>{KINDS[node.kind]}</strong>}
      {node.plain_english} {node.note && <span className={styles.note}>{node.note.text}</span>}
      {withQuotes && [node, ...more].map((item, n) => <Source key={n} of={item} withQuote />)}
    </>
  )
}
