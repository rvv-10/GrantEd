import { useLayoutEffect, useRef, type ReactNode } from 'react'
import { outline, type Corners } from './notch'

type Props = {
  as?: 'div' | 'section' | 'li' | 'article'
  surface: 'frost' | 'pane' | 'glacier' | 'petrol'
  className?: string
  behind?: ReactNode // a photo, cut to the same shape
  around?: string // a CSS selector for something else on the page that sits in a corner
  children: ReactNode
}

/**
 * A panel whose corners are cut away around whatever sits in them (`.corner-bottom` and
 * `.corner-top`). CSS can't do this, so the corners are measured and drawn again whenever a size
 * changes. Until then, and without JavaScript's help, it's a plain rounded panel.
 */
export function Notched({ as: Tag = 'div', surface, className, behind, around, children }: Props) {
  const body = useRef<HTMLSpanElement>(null)

  useLayoutEffect(() => {
    const drawn = body.current
    const panel = drawn?.parentElement
    if (!drawn || !panel || typeof ResizeObserver === 'undefined') return
    const inCorners = [...panel.querySelectorAll(':scope > .corner-bottom, :scope > .corner-top')]
    if (around) inCorners.push(...document.querySelectorAll(around))
    const draw = () => cut(panel, drawn, inCorners)
    draw()
    const observer = new ResizeObserver(draw)
    for (const element of [panel, ...inCorners]) observer.observe(element)
    return () => observer.disconnect()
  }, [around])

  return (
    <Tag className={`notched ${surface} ${className ?? ''}`}>
      <span ref={body} className="notched-body" aria-hidden="true">
        <span>{behind}</span>
        <svg>
          <path />
        </svg>
      </span>
      {children}
    </Tag>
  )
}

function cut(panel: Element, body: Element, inCorners: Element[]) {
  const box = panel.getBoundingClientRect()
  if (box.width === 0) return
  const root = getComputedStyle(document.documentElement)
  const gap = parseFloat(root.getPropertyValue('--notch-gap'))
  const radius = parseFloat(root.getPropertyValue('--radius-panel'))

  const corners: Corners = {}
  for (const element of inCorners) {
    const item = element.getBoundingClientRect()
    if (item.width === 0) continue // hidden at this size
    const isLeft = item.left + item.width / 2 < box.left + box.width / 2
    const isTop = item.top < box.top + box.height / 2
    corners[isTop ? (isLeft ? 'topLeft' : 'topRight') : isLeft ? 'bottomLeft' : 'bottomRight'] = {
      width: (isLeft ? item.right - box.left : box.right - item.left) + gap,
      height: (isTop ? item.bottom - box.top : box.bottom - item.top) + gap,
    }
  }
  const path = outline(box.width, box.height, corners, radius)
  const [fill, edge] = body.children
  ;(fill as HTMLElement).style.clipPath = `path("${path}")`
  edge.setAttribute('viewBox', `0 0 ${box.width} ${box.height}`)
  edge.firstElementChild?.setAttribute('d', path)
}
