import type { ReactNode } from 'react'

type Props = { title: string; id?: string; describedBy?: string; children?: ReactNode }

/**
 * Every page's title and main heading. React moves <title> into the page's <head>. `tabIndex={-1}`
 * lets the layout move focus here after a page change, without adding a stop for the Tab key.
 */
export function PageHeading({ title, id, describedBy, children }: Props) {
  return (
    <>
      <title>{`${title} | GrantEd`}</title>
      <h1 id={id} aria-describedby={describedBy} tabIndex={-1}>
        {children ?? title}
      </h1>
    </>
  )
}
