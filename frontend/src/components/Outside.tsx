import type { ReactNode } from 'react'

/**
 * A link to someone else's website. In a tab of its own, so that a student doesn't lose their
 * place, or an answer that's never saved (ADR 0012).
 */
export function Outside(props: { to: string; className?: string; children: ReactNode }) {
  return (
    <a href={props.to} target="_blank" rel="noreferrer" className={props.className}>
      {props.children}
      <span className="visually-hidden"> (opens in a new tab)</span>
    </a>
  )
}
