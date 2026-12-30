import { kindOf } from './kinds'
import type { Amount, ListedScheme, Result, Window } from './services/api'

/** Dates have no time, so they're read and written in UTC. Otherwise some would show a day early. */
const DAY = new Intl.DateTimeFormat('en-IE', { dateStyle: 'long', timeZone: 'UTC' })

export function date(day: string): string {
  return DAY.format(new Date(`${day}T00:00:00Z`))
}

/** Today in Ireland, wherever the browser is, as YYYY-MM-DD. */
export function today(): string {
  return new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Dublin' }).format(new Date())
}

const NUMBERS = 'no one two three four five six seven eight nine ten eleven twelve'.split(' ')

/** "three", but "13": long numbers are easier to read as digits. */
export function count(number: number): string {
  return NUMBERS[number] ?? String(number)
}

export function capital(text: string): string {
  return text.charAt(0).toUpperCase() + text.slice(1)
}

const MONTH = 30 * 24 * 60 * 60 * 1000

/** "31 May", with the year only if it isn't clear: the day is almost a year away, or more. */
export function shortDate(day: string, from: string): string {
  const isClear = Math.abs(Date.parse(day) - Date.parse(from)) < 11 * MONTH
  return new Intl.DateTimeFormat('en-IE', {
    day: 'numeric',
    month: 'long',
    year: isClear ? undefined : 'numeric',
    timeZone: 'UTC',
  }).format(Date.parse(day))
}

/** "Dec" or "December". `month` can be a day or YYYY-MM. */
export function monthName(month: string, style: 'short' | 'long' = 'long'): string {
  return new Intl.DateTimeFormat('en-IE', { month: style, timeZone: 'UTC' })
    .format(Date.parse(`${month.slice(0, 7)}-01`))
    .slice(0, style === 'short' ? 3 : undefined) // "Sept" is the odd one out
}

export function money(amount: string, currency: Amount['currency']): string {
  return new Intl.NumberFormat('en-IE', {
    style: 'currency',
    currency,
    currencyDisplay: 'narrowSymbol',
    trailingZeroDisplay: 'stripIfInteger',
  }).format(Number(amount))
}

/** What the recorded dates say. It never says "open" unless the API does. */
export function windowWords({ status, opens_on, closes_on, missing }: Window): string {
  switch (status) {
    case 'open':
      return closes_on ? `Open until ${date(closes_on)}` : 'Open'
    case 'closed':
      return closes_on ? `Closed on ${date(closes_on)}` : 'Closed'
    case 'not_open_yet':
      return opens_on ? `Opens on ${date(opens_on)}` : 'Not open yet'
    case 'no_dates':
      return 'No application needed'
    case 'check':
      if (closes_on) return `Closes on ${date(closes_on)}`
      if (missing.closes_on === 'not_applicable') return 'No closing date'
      return missing.closes_on === 'not_stated'
        ? 'No dates published: ask the provider'
        : 'We couldn’t confirm the dates: ask the provider'
  }
}

const PERIODS: Record<Amount['frequency'], string> = {
  per_academic_year: 'a year',
  per_tax_year: 'a tax year',
  one_off: 'in total',
}

export function amountWords({ amount, amount_type, currency, frequency }: Amount): string {
  const most = amount_type === 'up_to' ? 'Up to ' : ''
  return `${most}${money(amount, currency)} ${PERIODS[frequency]}`
}

/** What kind of help it is, because a loan, a tax credit and a fee payment don't feel like money. */
export function howItWorks(
  { benefit_type, discretionary }: Pick<Result, 'benefit_type' | 'discretionary'>,
  amounts: Amount[],
): string[] {
  const toCollege = amounts.length > 0 && amounts.every(({ paid_to }) => paid_to === 'institution')
  const kinds: Record<Result['benefit_type'], string> = {
    grant: '',
    scholarship: toCollege ? 'It goes straight to your college.' : '',
    loan: toCollege
      ? 'You pay it back. It goes straight to your college.'
      : 'It’s a loan, so you pay it back.',
    tax_credit: 'It comes off an Income Tax bill, so it isn’t paid out like a grant.',
    tax_relief: 'It comes off an Income Tax bill, so it isn’t paid out like a grant.',
    fee_payment: 'It goes towards your fees, not into your account.',
    service: 'It’s support, not money in your account.',
  }
  const limited = 'Places or funds are limited, so fitting the rules isn’t a guarantee.'
  return [kinds[benefit_type], discretionary ? limited : ''].filter(Boolean)
}

/** Whole euro or pounds, never rounded up. The exact figure is on the scheme's page. */
function roughly({ amount, currency }: Amount): string {
  return money(String(Math.floor(Number(amount))), currency)
}

type Valued = Pick<ListedScheme, 'category' | 'benefit_type' | 'amounts'>

/** The few big words on a card: the recorded amounts, or why there aren't any. */
export function headline({ category, benefit_type, amounts }: Valued): string {
  const main = mainAmounts(amounts, benefit_type)
  if (main.length === 0) {
    if (benefit_type === 'service') return 'Support, not cash'
    if (benefit_type === 'fee_payment') return 'Help with your fees'
    return category === 'hardship' ? 'Your college decides' : 'Amount not published'
  }
  const least = main[0]
  const most = main[main.length - 1]
  const each = [...new Set(main.map(roughly))]
  const limit = main.some(({ amount_type }) => amount_type === 'up_to') ? 'Up to ' : ''
  if (each.length < 3) return limit + each.join(' or ')
  return limit ? `Up to ${roughly(most)}` : `${roughly(least)} to ${roughly(most)}`
}

/** The small words under the headline: how often, and where the money goes. */
export function smallPrint({ category, benefit_type, amounts }: Valued): string {
  const main = mainAmounts(amounts, benefit_type)
  if (main.length === 0) return category === 'hardship' ? 'there’s no set amount' : ''
  const kind = kindOf({ category })
  const often = main.every(({ frequency }) => frequency === 'one_off') ? 'in total' : 'a year'
  const toCollege = main.every(({ paid_to }) => paid_to === 'institution')
  const depends = new Set(main.map(roughly)).size > 2 ? ', depending on your situation' : ''
  if (kind === 'tax') return `off an Income Tax bill${depends}`
  const where = benefit_type === 'loan' ? 'as a loan' : toCollege ? 'paid to your college' : ''
  const grants = amounts.filter(
    (amount) => amount.benefit_type === 'grant' && !main.includes(amount),
  )
  const plus = grants.length > 0 ? `, plus a grant of up to ${roughly(largest(grants))}` : ''
  return [often, where].filter(Boolean).join(', ') + plus + depends
}

/** Smallest first. A loan that comes with a grant is a loan first. */
function mainAmounts(amounts: Amount[], type: ListedScheme['benefit_type']): Amount[] {
  const same = amounts.filter(({ benefit_type }) => benefit_type === type)
  return (same.length > 0 ? same : amounts).toSorted(
    (one, other) => Number(one.amount) - Number(other.amount),
  )
}

function largest(amounts: Amount[]): Amount {
  return amounts.reduce((most, next) => (Number(next.amount) > Number(most.amount) ? next : most))
}

/** Where a scheme is in its year. `unsure`: the official pages don't give the dates. */
export type State = 'now' | 'soon' | 'closed' | 'unsure'
export type Standing = { state: State; isOpen: boolean; first: string; second: string }

/** The one window that says the most: open before opening soon, and the next date before a later one. */
export function mainWindow(windows: Window[]): Window | undefined {
  const those = (status: Window['status']) => windows.filter((window) => window.status === status)
  const byClosing = (some: Window[]) =>
    some.toSorted((one, other) => (one.closes_on ?? '9').localeCompare(other.closes_on ?? '9'))
  const soon = those('not_open_yet').toSorted((one, other) =>
    (one.opens_on ?? '9').localeCompare(other.opens_on ?? '9'),
  )
  const [open] = byClosing(those('open'))
  const [check] = byClosing(those('check'))
  return open ?? soon[0] ?? those('no_dates')[0] ?? check ?? byClosing(those('closed')).at(-1)
}

/** Two short lines about when to apply. It says "open" only if the recorded dates do. */
export function standing(
  { category, windows }: Pick<ListedScheme, 'category' | 'windows'>,
  year: string,
  now = today(),
): Standing {
  const kind = kindOf({ category })
  const window = mainWindow(windows)
  const line = (state: State, first: string, second = '', isOpen = false): Standing => ({
    state,
    isOpen,
    first,
    second,
  })
  if (window) {
    const { status, opens_on, closes_on, missing } = window
    const closes = closes_on ? `Closes ${shortDate(closes_on, now)}` : ''
    if (status === 'open') return line('now', 'Open now', closes || 'No closing date', true)
    if (status === 'closed') return line('closed', `Closed ${shortDate(closes_on ?? now, now)}`)
    if (status === 'not_open_yet') {
      return line('soon', opens_on ? `Opens ${shortDate(opens_on, now)}` : 'Not open yet', closes)
    }
    if (status === 'no_dates') return line('now', 'No application needed')
    if (closes) return line('now', closes, 'Check if it’s open yet')
    if (missing.closes_on === 'not_applicable') return line('now', 'No closing date')
  }
  // The dates aren't published, or couldn't be confirmed.
  if (kind === 'tax') return line('now', `Claim for ${year}`, 'Through Revenue')
  if (kind === 'fund') return line('now', 'Ask your college', 'It has the dates')
  return line('unsure', 'Ask for the dates', 'We couldn’t find them')
}
