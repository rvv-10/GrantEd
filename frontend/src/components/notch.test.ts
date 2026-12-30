import { expect, test } from 'vitest'
import { outline } from './notch'

test('a panel with nothing cut away is a rounded rectangle', () => {
  const path = outline(200, 100, {}, 20)
  expect(path).toMatch(/^M0\.0 20\.0A20\.0 20\.0 0 0 1 20\.0 0\.0L.*Z$/)
  expect(path.match(/A/g)).toHaveLength(4)
})

test('a cut corner adds two turns and one inward curve', () => {
  const path = outline(200, 100, { bottomRight: { width: 60, height: 50 } }, 20)
  expect(path.match(/A/g)).toHaveLength(6)
  expect(path.match(/A20\.0 20\.0 0 0 0/g)).toHaveLength(1)
})

test('a curve never needs more room than its side has', () => {
  const path = outline(200, 100, { topRight: { width: 60, height: 10 } }, 20)
  expect(path).toContain('A5.0 5.0')
  expect(path).not.toMatch(/NaN|-\d/)
})
