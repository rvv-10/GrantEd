import { useId, useState, type ReactNode } from 'react'
import { Icon, KindIcon } from '../../components/Icon'
import { KIND_CODES, kindOf, KINDS, type Kind } from '../../kinds'
import { JURISDICTIONS, LEVELS, OPEN_COLLEGES } from '../../labels'
import type { ListedScheme } from '../../services/api'
import { countHidden, type Filters } from './filters'
import styles from './SchemeFilters.module.css'
import { useSaved } from './SavedProvider'

type Props = {
  schemes: Pick<ListedScheme, 'category' | 'jurisdiction'>[]
  filters: Filters
  onChange: (filters: Filters) => void
  isShort?: boolean // for results: the answers already say which college and level
}

/** The list changes as they choose, so there's no button to press. Nothing is sent anywhere. */
export function SchemeFilters({ schemes, filters, onChange, isShort }: Props) {
  const { saved } = useSaved()
  const [isOpen, setIsOpen] = useState(false)
  const more = useId()
  const change = (changed: Partial<Filters>) => onChange({ ...filters, ...changed })
  const { kind } = filters
  const used = new Set(schemes.map(kindOf))
  const kinds = KIND_CODES.filter((code) => used.has(code))
  const places = new Set(schemes.map(({ jurisdiction }) => jurisdiction))
  const hidden = countHidden(filters)

  return (
    <search className={`panel pane ${styles.filters}`}>
      <div className={`${styles.first} ${isShort ? styles.short : ''}`}>
        <label className={styles.search}>
          <Icon sign="search" />
          <span className="visually-hidden">Search schemes</span>
          <input
            type="search"
            placeholder="Search"
            autoComplete="off"
            value={filters.search}
            onChange={(event) => change({ search: event.target.value })}
          />
        </label>
        {!isShort && (
          <Choice
            label="Type"
            className={styles.type}
            value={kind ?? ''}
            options={[['', 'All types'], ...kinds.map((code) => [code, KINDS[code].name] as const)]}
            onChange={(code) => change({ kind: (code || null) as Kind | null })}
          />
        )}
        <Choice
          label="Status"
          isLabelHidden
          value={filters.status}
          options={[
            ['', 'Any status'],
            ['now', 'Available now'],
            ['soon', 'Opening soon'],
            ['closed', 'Closed'],
          ]}
          onChange={(status) => change({ status } as Partial<Filters>)}
        />
        <Choice
          label="Sort by"
          isLabelHidden
          value={filters.sort}
          options={[
            ['soonest', 'Soonest'],
            ['closing', 'Closing date'],
            ['name', 'A to Z'],
          ]}
          onChange={(sort) => change({ sort } as Partial<Filters>)}
        />
        <button
          type="button"
          className={styles.saved}
          aria-pressed={filters.onlySaved}
          onClick={() => change({ onlySaved: !filters.onlySaved })}
        >
          <Icon sign="save" />
          <span>Saved {saved.size}</span>
        </button>
      </div>
      <fieldset className={styles.kinds}>
        <legend className="visually-hidden">Kind of support</legend>
        {kinds.map((code) => (
          <button
            key={code}
            type="button"
            aria-pressed={kind === code}
            onClick={() => change({ kind: kind === code ? null : code })}
          >
            <KindIcon kind={code} />
            {KINDS[code].name}
          </button>
        ))}
        {!isShort && (
          <button
            type="button"
            className={styles.more}
            aria-expanded={isOpen}
            aria-controls={more}
            onClick={() => setIsOpen(!isOpen)}
          >
            More filters{hidden > 0 && ` (${hidden} on)`}
            <Icon sign="down" size={18} />
          </button>
        )}
      </fieldset>
      <div id={more} className={styles.fold} hidden={!isOpen}>
        <Choice
          label="Your college"
          value={filters.college}
          options={[['', 'Any'], ...OPEN_COLLEGES]}
          onChange={(college) => change({ college } as Partial<Filters>)}
        />
        <Choice
          label="Your level"
          value={filters.level}
          options={[['', 'Any'], ...Object.entries(LEVELS)]}
          onChange={(level) => change({ level } as Partial<Filters>)}
        />
        {places.size > 1 && (
          <Choice
            label="Provider is in"
            value={filters.jurisdiction}
            options={[['', 'Anywhere'], ...Object.entries(JURISDICTIONS)]}
            onChange={(jurisdiction) => change({ jurisdiction } as Partial<Filters>)}
          />
        )}
        <p className="muted">
          Your college and level hide a scheme only if its rules say no. What’s left may still have
          other conditions.
        </p>
      </div>
    </search>
  )
}

type ChoiceProps = {
  label: ReactNode
  isLabelHidden?: boolean
  className?: string
  value: string
  options: (readonly [string, string])[]
  onChange: (value: string) => void
}

function Choice({ label, isLabelHidden, className, value, options, onChange }: ChoiceProps) {
  return (
    <label className={`${styles.choice} ${className ?? ''}`}>
      <span className={isLabelHidden ? 'visually-hidden' : undefined}>{label}</span>
      <select value={value} onChange={(event) => onChange(event.target.value)}>
        {options.map(([code, words]) => (
          <option key={code} value={code}>
            {words}
          </option>
        ))}
      </select>
      <Icon sign="down" size={18} />
    </label>
  )
}
