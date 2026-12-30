import { expect, test } from 'vitest'
import type { Amount, Window } from './services/api'
import {
  amountWords,
  headline,
  howItWorks,
  money,
  smallPrint,
  standing,
  windowWords,
} from './words'

const WINDOW: Window = {
  applies_to: 'Everyone',
  status: 'open',
  opens_on: '2026-04-01',
  closes_on: '2026-11-05',
  missing: {},
}
const closed: Window = { ...WINDOW, status: 'closed' }
const unknown: Window = { ...WINDOW, status: 'check', opens_on: null, closes_on: null }

test.each<[string, Window]>([
  ['Open until 5 November 2026', WINDOW],
  ['Open', { ...WINDOW, closes_on: null }],
  ['Closed on 5 November 2026', closed],
  ['Opens on 1 April 2026', { ...WINDOW, status: 'not_open_yet' }],
  ['No application needed', { ...unknown, status: 'no_dates' }],
  ['Closes on 5 November 2026', { ...WINDOW, status: 'check', opens_on: null }],
  ['No closing date', { ...unknown, missing: { closes_on: 'not_applicable' } }],
  ['No dates published: ask the provider', { ...unknown, missing: { closes_on: 'not_stated' } }],
  [
    'We couldn’t confirm the dates: ask the provider',
    { ...unknown, missing: { closes_on: 'unknown' } },
  ],
])('a window reads “%s”', (words, window) => {
  expect(windowWords(window)).toBe(words)
})

const AMOUNT: Amount = {
  component: 'grant',
  amount: '5000.00',
  amount_type: 'exact',
  currency: 'EUR',
  benefit_type: 'grant',
  paid_to: 'student',
  frequency: 'per_academic_year',
  calculation_note: null,
  effective_from: '2026-08-01',
  effective_to: '2027-07-31',
}
const loan: Amount = { ...AMOUNT, amount: '11750.00', amount_type: 'up_to', benefit_type: 'loan' }

test.each<[string, Amount]>([
  ['€5,000 a year', AMOUNT],
  ['Up to €11,750 a year', loan],
  ['€1,000 a tax year', { ...AMOUNT, amount: '1000.00', frequency: 'per_tax_year' }],
  ['€1,000 in total', { ...AMOUNT, amount: '1000.00', frequency: 'one_off' }],
])('an amount reads “%s”', (words, amount) => {
  expect(amountWords(amount)).toBe(words)
})

test('money keeps its cents and its currency', () => {
  expect(money('8134.32', 'EUR')).toBe('€8,134.32')
  expect(money('490.00', 'GBP')).toBe('£490')
})

test('a loan, a tax credit and a payment to the college are never mistaken for cash', () => {
  const toCollege: Amount = { ...loan, paid_to: 'institution' }
  expect(howItWorks({ benefit_type: 'loan', discretionary: false }, [loan])[0]).toMatch(
    /pay it back/,
  )
  expect(howItWorks({ benefit_type: 'loan', discretionary: false }, [toCollege])[0]).toMatch(
    /college/,
  )
  expect(howItWorks({ benefit_type: 'tax_credit', discretionary: false }, [])[0]).toMatch(
    /Income Tax/,
  )
  expect(howItWorks({ benefit_type: 'grant', discretionary: false }, [AMOUNT])).toEqual([])
  expect(howItWorks({ benefit_type: 'grant', discretionary: true }, [AMOUNT])[0]).toMatch(/limited/)
})

const GRANT: Amount = {
  component: 'Grant',
  benefit_type: 'grant',
  amount: '627.00',
  amount_type: 'exact',
  currency: 'EUR',
  frequency: 'per_academic_year',
  calculation_note: null,
  paid_to: 'student',
  effective_from: '2026-08-01',
  effective_to: '2027-07-31',
}
const most: Amount = { ...GRANT, amount: '8134.50' }
const valued = (amounts: Amount[], more: Partial<Parameters<typeof headline>[0]> = {}) => ({
  category: 'government_grant' as const,
  benefit_type: 'grant' as const,
  amounts,
  ...more,
})

test.each([
  ['€627', [GRANT]],
  ['€627 or €8,134', [most, GRANT]], // never rounded up
  ['€627 to €8,134', [GRANT, most, { ...GRANT, amount: '900.00' }]],
  ['Up to €8,134', [GRANT, { ...GRANT, amount: '900.00' }, { ...most, amount_type: 'up_to' }]],
  ['Amount not published', []],
] as [string, Amount[]][])('a card says %s', (words, amounts) => {
  expect(headline(valued(amounts))).toBe(words)
})

test('a card says why there’s no amount, and how a loan is paid', () => {
  expect(headline(valued([], { category: 'hardship' }))).toBe('Your college decides')
  expect(headline(valued([], { benefit_type: 'service' }))).toBe('Support, not cash')
  const lent: Amount = { ...most, benefit_type: 'loan' }
  const mixed = valued([GRANT, lent], { category: 'government_loan', benefit_type: 'loan' })
  expect(headline(mixed)).toBe('€8,134') // a loan first, and the grant after it
  expect(smallPrint(mixed)).toBe('a year, as a loan, plus a grant of up to €627')
  expect(smallPrint(valued([{ ...GRANT, frequency: 'one_off' }]))).toBe('in total')
})

test('only the recorded dates can make a scheme open', () => {
  const NOW = '2026-10-01'
  const where = (
    windows: Window[],
    category: 'government_grant' | 'hardship' = 'government_grant',
  ) => standing({ category, windows }, '2026-27', NOW)
  expect(where([WINDOW])).toMatchObject({ state: 'now', isOpen: true, first: 'Open now' })
  expect(where([closed]).state).toBe('closed')
  expect(where([closed, { ...WINDOW, status: 'not_open_yet' }]).state).toBe('soon')
  expect(where([{ ...WINDOW, status: 'check', opens_on: null }])).toMatchObject({
    isOpen: false,
    second: 'Check if it’s open yet',
  })
  expect(where([])).toMatchObject({ state: 'unsure', isOpen: false })
  expect(where([], 'hardship').first).toBe('Ask your college')
})
