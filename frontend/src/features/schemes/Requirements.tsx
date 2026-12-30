import { Icon } from '../../components/Icon'
import { Mark } from '../../components/Mark'
import { Source } from '../../components/Source'
import type { Fact, Requirement, RuleGroup } from '../../services/api'
import styles from './Scheme.module.css'

type Node = RuleGroup | Requirement

/** The same tree the engine judges, in plain English: one line for each thing that has to be true. */
export function Requirements({ of: rule, facts }: { of: Node; facts: Fact[] }) {
  // At the top, everything is needed. A rule that's a single choice is one line.
  const lines = 'items' in rule && rule.kind === 'all' ? rule.items : [rule]
  return <Lines of={lines} facts={facts} />
}

function Lines({ of: nodes, facts }: { of: Node[]; facts: Fact[] }) {
  return (
    <ul role="list" className={styles.lines}>
      {nodes.map((node, position) => (
        // The rule never changes while the page is open, so a position is a safe key.
        <li key={position}>
          {'items' in node ? (
            <Choice group={node} facts={facts} />
          ) : (
            <Line node={node} facts={facts} />
          )}
        </li>
      ))}
    </ul>
  )
}

function Line({ node, facts }: { node: Requirement; facts: Fact[] }) {
  const more = facts.filter(({ fact }) => fact.startsWith(`rule.${node.id}.`))
  return (
    <details>
      <summary>
        <Mark outcome={node.kind === 'condition' ? 'open' : 'maybe'} />
        <span>
          {KINDS[node.kind]}
          {node.plain_english}
          {node.note && <small>{node.note.text}</small>}
        </span>
        <Icon sign="down" size={22} />
      </summary>
      <div className={styles.official}>
        {[node, ...more].map((item, position) => (
          <Source key={position} of={item} withQuote />
        ))}
      </div>
    </details>
  )
}

const KINDS: Record<Requirement['kind'], string> = {
  condition: '',
  check: '', // the question mark says it, and so do the words for a screen reader
  exception: 'Possible exception: ',
}

/** Several ways to meet one requirement: the first is on the line, and the rest are inside. */
function Choice({ group, facts }: { group: RuleGroup; facts: Fact[] }) {
  const others = group.items.length - 1
  const rest =
    group.kind === 'any'
      ? `or ${others} other ${others === 1 ? 'way' : 'ways'}`
      : `and ${others} more`
  return (
    <details>
      <summary>
        <Mark outcome="open" />
        <span>
          {group.kind === 'not' && 'Not this: '}
          {firstOf(group).plain_english} {others > 0 && <em>{rest}</em>}
        </span>
        <Icon sign="down" size={22} />
      </summary>
      <div className={styles.inside}>
        <p className="visually-hidden">{GROUPS[group.kind]}</p>
        <Lines of={group.items} facts={facts} />
      </div>
    </details>
  )
}

const GROUPS: Record<RuleGroup['kind'], string> = {
  all: 'All of these:',
  any: 'At least one of these:',
  not: 'Not this:',
}

function firstOf(node: Node): Requirement {
  return 'items' in node ? firstOf(node.items[0]) : node
}
