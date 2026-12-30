import { createContext, useContext, useState, type ReactNode } from 'react'
import { Icon } from '../../components/Icon'

type Saved = { saved: ReadonlySet<string>; toggle: (schemeId: string) => void }

const Context = createContext<Saved | null>(null)

/** Schemes a student marks to look at again. Like the answers, only in this tab's memory. */
export function SavedProvider({ children }: { children: ReactNode }) {
  const [saved, setSaved] = useState<ReadonlySet<string>>(new Set())
  const toggle = (schemeId: string) =>
    setSaved((before) => {
      const after = new Set(before)
      if (!after.delete(schemeId)) after.add(schemeId)
      return after
    })
  return <Context value={{ saved, toggle }}>{children}</Context>
}

export function useSaved() {
  const context = useContext(Context)
  if (!context) throw new Error('useSaved needs a SavedProvider above it')
  return context
}

export function SaveButton({ scheme }: { scheme: { id: string; name: string } }) {
  const { saved, toggle } = useSaved()
  return (
    <button
      type="button"
      className="save"
      aria-pressed={saved.has(scheme.id)}
      aria-label={`Save ${scheme.name}`}
      title="Saved until you close this tab"
      onClick={() => toggle(scheme.id)}
    >
      <Icon sign="save" />
    </button>
  )
}
