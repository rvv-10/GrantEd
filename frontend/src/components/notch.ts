type Corner = { width: number; height: number } | undefined
export type Corners = {
  topLeft?: Corner
  topRight?: Corner
  bottomRight?: Corner
  bottomLeft?: Corner
}
type Point = { x: number; y: number; inward: boolean }

/** The outline of a panel as an SVG path. A corner with a size is cut away, with rounded edges. */
export function outline(width: number, height: number, corners: Corners, radius: number): string {
  const points = corner(corners.topLeft, 0, 0, 1, 1, true)
    .concat(corner(corners.topRight, width, 0, -1, 1, false))
    .concat(corner(corners.bottomRight, width, height, -1, -1, true))
    .concat(corner(corners.bottomLeft, 0, height, 1, -1, false))
  return points.map((point, i) => round(points, point, i, radius)).join('') + 'Z'
}

/** One point for a whole corner, or three around what's cut away. They go clockwise. */
function corner(
  cut: Corner,
  x: number,
  y: number,
  right: 1 | -1,
  down: 1 | -1,
  sideFirst: boolean,
) {
  if (!cut) return [{ x, y, inward: false }]
  const side = { x, y: y + cut.height * down, inward: false }
  const inside = { x: x + cut.width * right, y: y + cut.height * down, inward: true }
  const end = { x: x + cut.width * right, y, inward: false }
  return sideFirst ? [side, inside, end] : [end, inside, side]
}

/** Stop a little before the point, turn in an arc, and carry on. */
function round(points: Point[], point: Point, i: number, radius: number): string {
  const before = points[(i + points.length - 1) % points.length]
  const after = points[(i + 1) % points.length]
  const toBefore = Math.hypot(before.x - point.x, before.y - point.y)
  const toAfter = Math.hypot(after.x - point.x, after.y - point.y)
  const turn = Math.min(radius, toBefore / 2, toAfter / 2)
  const on = (other: Point, distance: number) => {
    const x = point.x + ((other.x - point.x) * turn) / distance
    const y = point.y + ((other.y - point.y) * turn) / distance
    return `${x.toFixed(1)} ${y.toFixed(1)}`
  }
  const size = turn.toFixed(1)
  const direction = point.inward ? 0 : 1
  const start = i === 0 ? 'M' : 'L'
  return `${start}${on(before, toBefore)}A${size} ${size} 0 0 ${direction} ${on(after, toAfter)}`
}
