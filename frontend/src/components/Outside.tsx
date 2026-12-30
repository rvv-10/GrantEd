import type { ReactNode } from 'react'

/**
 * A link to someone else's website. Answers and results are only in this tab's memory (ADR 0001),
 * so following it in the same tab would lose them.
 */
export function Outside(props: { to: string; className?: string; children: ReactNode }) {
  return (
    <a href={props.to} target="_blank" rel="noreferrer" className={props.className}>
      {props.children}
      <span className="visually-hidden"> (opens in a new tab)</span>
    </a>
  )
}
