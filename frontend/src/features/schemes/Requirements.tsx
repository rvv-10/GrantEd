import { Icon } from '../../components/Icon'
import { Mark } from '../../components/Mark'
import { Source } from '../../components/Source'
import type { Fact, Line as Judged, Requirement, RuleGroup } from '../../services/api'
import { MARKS } from './marks'
import styles from './Scheme.module.css'

type Node = RuleGroup | Requirement
type Props = { of: Node; facts: Fact[]; marks?: Judged[] }

/**
 * The same tree the engine judges, in plain English: one line for each thing that has to be true.
 * `marks` says how each line came out for this student. It has the same shape as the rule.
 */
export function Requirements({ of: rule, facts, marks }: Props) {
  // At the top, everything is needed. A rule that's a single choice is one line.
  const lines = 'items' in rule && rule.kind === 'all' ? rule.items : [rule]
  return <Lines of={lines} facts={facts} marks={marks} />
}

function Lines({ of: nodes, facts, marks }: { of: Node[]; facts: Fact[]; marks?: Judged[] }) {
  return (
    <ul role="list" className={styles.lines}>
      {nodes.map((node, position) => (
        // The rule never changes while the page is open, so a position is a safe key.
        <li key={position}>
          {'items' in node ? (
            <Choice group={node} facts={facts} judged={marks?.[position]} />
          ) : (
            <Line node={node} facts={facts} judged={marks?.[position]} />
          )}
        </li>
      ))}
    </ul>
  )
}

type LineProps = { node: Requirement; facts: Fact[]; judged?: Judged }

function Line({ node, facts, judged }: LineProps) {
  const more = facts.filter(({ fact }) => fact.startsWith(`rule.${node.id}.`))
  const unmarked = node.kind === 'condition' ? 'open' : 'maybe'
  return (
    <details>
      <summary>
        <Mark outcome={judged ? MARKS[judged.mark].outcome : unmarked} />
        <span>
          {KINDS[node.kind]}
          {node.plain_english}
          <InWords of={judged} />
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

/** What the mark says, for a screen reader. */
function InWords({ of: judged }: { of?: Judged }) {
  return judged && <span className="visually-hidden"> ({MARKS[judged.mark].words})</span>
}

const KINDS: Record<Requirement['kind'], string> = {
  condition: '',
  check: '', // the question mark says it, and so do the words for a screen reader
  exception: 'Possible exception: ',
}

type ChoiceProps = { group: RuleGroup; facts: Fact[]; judged?: Judged }

/** Several ways to meet one requirement: one is on the line, and all of them are inside. */
function Choice({ group, facts, judged }: ChoiceProps) {
  const others = group.items.length - 1
  const rest =
    group.kind === 'any'
      ? `or ${others} other ${others === 1 ? 'way' : 'ways'}`
      : `and ${others} more`
  return (
    <details>
      <summary>
        <Mark outcome={judged ? MARKS[judged.mark].outcome : 'open'} />
        <span>
          {group.kind === 'not' && 'Not this: '}
          {closest(group, judged).plain_english} {others > 0 && <em>{rest}</em>}
          <InWords of={judged} />
        </span>
        <Icon sign="down" size={22} />
      </summary>
      <div className={styles.inside}>
        <p className="visually-hidden">{GROUPS[group.kind]}</p>
        <Lines of={group.items} facts={facts} marks={judged?.lines} />
      </div>
    </details>
  )
}

const GROUPS: Record<RuleGroup['kind'], string> = {
  all: 'All of these:',
  any: 'At least one of these:',
  not: 'Not this:',
}

/** The one that came out as the whole group did, so its words fit the mark. Otherwise the first. */
function closest(node: Node, judged?: Judged): Requirement {
  if (!('items' in node)) return node
  const same = judged?.lines.findIndex(({ mark }) => mark === judged.mark) ?? -1
  const position = Math.max(same, 0)
  return closest(node.items[position], judged?.lines[position])
}
