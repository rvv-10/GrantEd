import type { ReactNode } from 'react'
import type { State } from '../../words'
import type { Filterable, Placed } from './filters'
import { SchemeCard, SchemeLines, type CardScheme } from './SchemeCard'
import styles from './Schemes.module.css'

type Item = Placed<Filterable & CardScheme>
type Props<One extends Item> = {
  placed: One[]
  isInOrder?: boolean // one list, in the order it came
  inside?: (item: One) => ReactNode // something more on each card
}

/** What a student can act on comes first. What has closed is one line each. */
export function SchemeGroups<One extends Item>({ placed, isInOrder, inside }: Props<One>) {
  if (isInOrder) return <Cards of={placed} title="In order" isTitleHidden inside={inside} />
  const those = (state: State) => placed.filter(({ standing }) => standing.state === state)
  const [now, unsure, soon, closed] = (['now', 'unsure', 'soon', 'closed'] as const).map(those)
  return (
    <>
      {now.length > 0 && <Cards of={now} title="Available now" inside={inside} />}
      {unsure.length > 0 && <Cards of={unsure} title="Ask for the dates" inside={inside} />}
      {soon.length + closed.length > 0 && (
        <div className={styles.later}>
          {soon.length > 0 && <Cards of={soon} title="Opening soon" inside={inside} />}
          {closed.length > 0 && (
            <section>
              <h2 className={styles.group}>Closed this year</h2>
              <div className={`panel pane ${styles.closed}`}>
                <SchemeLines items={closed} />
                {closed.some(({ scheme }) => scheme.id.startsWith('SCH-ROI-SUSI')) && (
                  <p className="muted">SUSI still takes some late applications.</p>
                )}
              </div>
            </section>
          )}
        </div>
      )}
    </>
  )
}

type CardsProps<One extends Item> = {
  of: One[]
  title: string
  isTitleHidden?: boolean
  inside?: (item: One) => ReactNode
}

function Cards<One extends Item>({ of: placed, title, isTitleHidden, inside }: CardsProps<One>) {
  return (
    <section className={isTitleHidden ? styles.untitled : undefined}>
      <h2 className={isTitleHidden ? 'visually-hidden' : styles.group}>{title}</h2>
      {/* The role looks unneeded, but Safari ignores a list that has no bullets. */}
      <ul role="list" className={styles.cards}>
        {placed.map((item) => (
          <SchemeCard key={item.scheme.id} scheme={item.scheme} standing={item.standing}>
            {inside?.(item)}
          </SchemeCard>
        ))}
      </ul>
    </section>
  )
}
