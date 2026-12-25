import { createContext, useContext, useState, type ReactNode } from 'react'
import { NO_FILTERS, type Filters } from './filters'

const Context = createContext<[Filters, (filters: Filters) => void] | null>(null)

/**
 * Keeps the filters while a student opens a scheme and comes back. Like the answers, they're only
 * in this tab's memory: a search for "disability" shouldn't be in an address, where the server's
 * log and the browser's history would keep it.
 */
export function FiltersProvider({ children }: { children: ReactNode }) {
  return <Context value={useState(NO_FILTERS)}>{children}</Context>
}

export function useFilters() {
  const context = useContext(Context)
  if (!context) throw new Error('useFilters needs a FiltersProvider above it')
  return context
}
