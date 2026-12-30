import { createContext, useContext, useState, type ReactNode } from 'react'
import { NO_FILTERS, type Filters } from './filters'

type Both = Record<'schemes' | 'results', Filters>

const Context = createContext<[Both, (both: Both) => void] | null>(null)

/**
 * Keeps the filters while a student opens a scheme and comes back. Like the answers, they're only
 * in this tab's memory: a search for "disability" shouldn't be in an address, where the server's
 * log and the browser's history would keep it.
 */
export function FiltersProvider({ children }: { children: ReactNode }) {
  const both = useState<Both>({ schemes: NO_FILTERS, results: NO_FILTERS })
  return <Context value={both}>{children}</Context>
}

/** The list of schemes and the results each have their own. */
export function useFilters(of: keyof Both) {
  const context = useContext(Context)
  if (!context) throw new Error('useFilters needs a FiltersProvider above it')
  const [both, setBoth] = context
  return [both[of], (filters: Filters) => setBoth({ ...both, [of]: filters })] as const
}
