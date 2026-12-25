import type { ReactNode } from 'react'

/**
 * Every page's title and main heading. React moves <title> into the page's <head>. `tabIndex={-1}`
 * lets the layout move focus here after a page change, without adding a stop for the Tab key.
 */
export function PageHeading({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <>
      <title>{`${title} | GrantEd`}</title>
      <h1 tabIndex={-1}>{children ?? title}</h1>
    </>
  )
}
