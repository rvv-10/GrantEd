import type { ReactNode } from 'react'
import { Outlet } from 'react-router'
import styles from './Sheet.module.css'

/** One light panel for a page that's mostly words. */
export function Sheet({ children }: { children?: ReactNode }) {
  return <div className={`panel frost ${styles.sheet}`}>{children ?? <Outlet />}</div>
}
