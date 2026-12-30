import { expect, test } from 'vitest'
import type { Found } from './found'
import { toActOn } from './found'

/** Only what the order needs. */
function found(
  id: string,
  more: { status?: string; closes?: string; met?: number; state?: string },
) {
  const { status = 'check', closes = null, met = 0, state = 'now' } = more
  const lines = [0, 1, 2, 3].map((line) => ({ mark: line < met ? 'yes' : 'check' }))
  const best = { windows: [{ status, closes_on: closes, missing: {} }], lines }
  return { scheme: { id }, standing: { state }, closes, best } as unknown as Found
}

test('what to act on: the nearest deadline, then the closest fit, and only what needs acting on', () => {
  const all = [
    found('looser', { met: 1 }),
    found('closer', { met: 3 }),
    found('later', { closes: '2027-02-01' }),
    found('sooner', { closes: '2027-01-11' }),
    found('automatic', { status: 'no_dates', met: 4 }),
    found('closed', { state: 'closed', closes: '2026-11-05' }),
  ]
  expect(toActOn(all).map(({ scheme }) => scheme.id)).toEqual([
    'sooner',
    'later',
    'closer',
    'looser',
  ])
})
