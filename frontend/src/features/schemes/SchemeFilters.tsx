import { useId, useState } from 'react'
import { CATEGORIES, COLLEGES, JURISDICTIONS, LEVELS } from '../../labels'
import type { ListedScheme } from '../../services/api'
import { countOn, NO_FILTERS, type Filters } from './filters'
import { useFilters } from './FiltersProvider'
import styles from './Schemes.module.css'

/** The list changes as they choose, so there's no button to press. Nothing is sent anywhere. */
export function SchemeFilters({ schemes }: { schemes: ListedScheme[] }) {
  const [filters, setFilters] = useFilters()
  const [isOpen, setIsOpen] = useState(false)
  const note = useId()
  const fold = useId()
  const on = countOn(filters)
  const change = (changed: Partial<Filters>) => setFilters({ ...filters, ...changed })
  const used = new Set(schemes.map(({ category }) => category))
  const categories = Object.entries(CATEGORIES).filter(([code]) => used.has(code as never))

  return (
    <search>
      <form className={styles.filters} onSubmit={(event) => event.preventDefault()}>
        <label className={styles.wide}>
          Search
          <input
            type="search"
            value={filters.search}
            onChange={(event) => change({ search: event.target.value })}
          />
        </label>
        {/* Only a narrow screen has this button. There, the filters would push the schemes off it. */}
        <button
          type="button"
          className={styles.fold}
          aria-expanded={isOpen}
          aria-controls={fold}
          onClick={() => setIsOpen(!isOpen)}
        >
          Filters{on > 0 && ` (${on} on)`}
        </button>
        <div id={fold} className={isOpen ? styles.more : `${styles.more} ${styles.folded}`}>
          <Choice
            label="Kind of support"
            value={filters.category}
            options={categories}
            onChange={(category) => change({ category } as Partial<Filters>)}
          />
          <Choice
            label="Provider is in"
            value={filters.jurisdiction}
            options={Object.entries(JURISDICTIONS)}
            onChange={(jurisdiction) => change({ jurisdiction } as Partial<Filters>)}
          />
          <Choice
            label="Your college"
            value={filters.college}
            options={Object.entries(COLLEGES)}
            describedBy={note}
            onChange={(college) => change({ college } as Partial<Filters>)}
          />
          <Choice
            label="Your level"
            value={filters.level}
            options={Object.entries(LEVELS)}
            describedBy={note}
            onChange={(level) => change({ level } as Partial<Filters>)}
          />
          <div className={`${styles.wide} ${styles.last}`}>
            <label className={styles.tick}>
              <input
                type="checkbox"
                checked={filters.hideClosed}
                onChange={(event) => change({ hideClosed: event.target.checked })}
              />
              Hide schemes that have closed
            </label>
            <button type="button" className={styles.clear} onClick={() => setFilters(NO_FILTERS)}>
              Clear filters
            </button>
          </div>
          <p id={note} className={`${styles.wide} ${styles.soft}`}>
            Your college and level hide a scheme only if its rules say no. What’s left may still
            have other conditions.
          </p>
        </div>
      </form>
    </search>
  )
}

type ChoiceProps = {
  label: string
  value: string
  options: [string, string][]
  describedBy?: string
  onChange: (value: string) => void
}

function Choice({ label, value, options, describedBy, onChange }: ChoiceProps) {
  return (
    <label>
      {label}
      <select
        value={value}
        aria-describedby={describedBy}
        onChange={(event) => onChange(event.target.value)}
      >
        <option value="">Any</option>
        {options.map(([code, words]) => (
          <option key={code} value={code}>
            {words}
          </option>
        ))}
      </select>
    </label>
  )
}
