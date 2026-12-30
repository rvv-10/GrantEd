import type { ReactNode } from 'react'
import type { Kind } from '../kinds'

/** Small signs, drawn for GrantEd: one line weight, on a 24 by 24 grid. */
const SIGNS = {
  arrow: <path d="M4 12h15M13 6l6 6-6 6" />,
  back: <path d="M20 12H5M11 6l-6 6 6 6" />,
  card: (
    <path d="M3 3l18 18M7 6h12a2 2 0 0 1 2 2v9M17 18H5a2 2 0 0 1-2-2V8a2 2 0 0 1 1-1.7M3 11h8" />
  ),
  desk: <path d="M4 20h16M5 20V10M19 20V10M9.5 20V10M14.5 20V10M3 10l9-6 9 6z" />,
  doc: <path d="M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6" />,
  down: <path d="M6 9l6 6 6-6" />,
  lock: (
    <>
      <rect x="5" y="11" width="14" height="9" rx="2" />
      <path d="M8.5 11V8a3.5 3.5 0 0 1 7 0v3" />
    </>
  ),
  maybe: (
    <>
      <path d="M7 8.3a5 5 0 1 1 7.4 4.4c-1.6.9-2.4 1.8-2.4 3.5" />
      <path d="M12 21v.1" />
    </>
  ),
  no: <path d="M6 6l12 12M18 6L6 18" />,
  out: <path d="M8 5h11v11M19 5L6 18" />,
  save: <path d="M6 4h12v16l-6-4.5L6 20z" />,
  search: (
    <>
      <circle cx="11" cy="11" r="6.5" />
      <path d="M16 16l5 5" />
    </>
  ),
  shield: (
    <>
      <path d="M12 3l8 3v6c0 4.5-3.3 7.8-8 9-4.7-1.2-8-4.5-8-9V6z" />
      <path d="M8.5 12l2.5 2.5L15.5 10" />
    </>
  ),
  skip: <path d="M5 6l7 6-7 6zM13 6l7 6-7 6" />,
  yes: <path d="M4.5 12.5l5 5L19.5 7" />,
} satisfies Record<string, ReactNode>

/** Every icon is a picture beside words that say the same, so a screen reader skips it. */
export function Icon({ sign, size = 20 }: { sign: keyof typeof SIGNS; size?: number }) {
  return (
    <svg className="icon" width={size} height={size} viewBox="0 0 24 24" aria-hidden="true">
      {SIGNS[sign]}
    </svg>
  )
}

const KINDS: Record<Kind, ReactNode> = {
  grant: (
    <>
      <circle className="tint" cx="9.5" cy="12" r="7" />
      <path d="M12.3 9.6a3.6 3.6 0 1 0 0 4.8M6 11.2h4M6 13h3.5M14.5 5.2a7 7 0 0 1 0 13.6M18 6.6a7 7 0 0 1 0 10.8" />
    </>
  ),
  loan: (
    <>
      <circle className="tint" cx="12" cy="12" r="3.6" />
      <path d="M3.5 12A8.5 8.5 0 0 1 18.7 6.8L20.5 9M20.5 4.2V9h-4.8M20.5 12A8.5 8.5 0 0 1 5.3 17.2L3.5 15M3.5 19.8V15h4.8" />
    </>
  ),
  award: (
    <>
      <path d="M8.3 14.2L6.8 21.5l5.2-3 5.2 3-1.5-7.3" />
      <circle className="tint" cx="12" cy="8.8" r="6.3" />
      <path d="M12 6l.9 1.8 2 .3-1.45 1.4.35 2L12 10.55 10.2 11.5l.35-2L9.1 8.1l2-.3z" />
    </>
  ),
  fund: (
    <>
      <path
        className="tint"
        d="M3 12.5a9 9 0 0 1 18 0c-1.5-1.5-4-1.5-6 0-1.8-1.5-4.2-1.5-6 0-2-1.5-4.5-1.5-6 0z"
      />
      <path d="M12 3.5V2.3M12 11.6v7a2.3 2.3 0 0 0 4.6 0" />
    </>
  ),
  support: (
    <>
      <circle className="tint" cx="12" cy="4.4" r="2.1" />
      <path d="M4.5 9.2c5 1.3 10 1.3 15 0M9.8 10.1v4L7.4 21M14.2 10.1v4L16.6 21M9.8 14.1h4.4" />
    </>
  ),
  tax: (
    <>
      <path
        className="tint"
        d="M5 2.8h14v18.4l-2.3-1.7-2.35 1.7L12 19.5l-2.35 1.7L7.3 19.5 5 21.2z"
      />
      <path d="M15 7.6l-6 7.2" />
      <circle cx="9.5" cy="8.4" r="1.3" />
      <circle cx="14.5" cy="14" r="1.3" />
    </>
  ),
}

/** One drawing for each kind of support. */
export function KindIcon({ kind }: { kind: Kind }) {
  return (
    <svg className="icon kind-icon" viewBox="0 0 24 24" aria-hidden="true">
      {KINDS[kind]}
    </svg>
  )
}
