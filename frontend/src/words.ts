import type { Amount, Result, Window } from './services/api'

/** Dates have no time, so they're read and written in UTC. Otherwise some would show a day early. */
const DAY = new Intl.DateTimeFormat('en-IE', { dateStyle: 'long', timeZone: 'UTC' })

export function date(day: string): string {
  return DAY.format(new Date(`${day}T00:00:00Z`))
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
      return 'No deadline'
    case 'check':
      if (closes_on) return `Closes on ${date(closes_on)}`
      if (missing.closes_on === 'not_applicable') return 'No closing date'
      return missing.closes_on === 'not_stated'
        ? 'No dates published: ask the provider'
        : 'We couldn’t confirm the dates: ask the provider'
  }
}

/** The next day something closes, of the windows that are open. */
function nextToClose(windows: Window[]): string | undefined {
  const dates = windows.map(({ status, closes_on }) => (status === 'open' ? closes_on : null))
  return dates.filter((day) => day !== null).toSorted()[0] // YYYY-MM-DD, so A to Z is by date
}

/** One line for the top of a card. With several windows, the dates themselves are listed below. */
export function deadline(windows: Window[]): string {
  if (windows.length === 0) return 'We couldn’t confirm the dates: ask the provider'
  const each = new Set(windows.map(windowWords))
  if (each.size === 1) return [...each][0]
  const has = (status: Window['status']) => windows.some((window) => window.status === status)
  if (has('open')) {
    const next = nextToClose(windows)
    return next ? `Open. The next closing date is ${date(next)}` : 'Open'
  }
  if (has('not_open_yet')) return 'Not open yet, with more than one opening date'
  if (has('check')) return 'The dates depend on your situation'
  return 'Closed'
}

export function isClosed({ windows }: { windows: Window[] }): boolean {
  return windows.length > 0 && windows.every(({ status }) => status === 'closed')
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

/** The recorded range, not an estimate for this student. Null if no amount is recorded. */
export function worth(amounts: Amount[]): string | null {
  if (amounts.length === 0) return null
  const ordered = amounts.toSorted((one, other) => Number(one.amount) - Number(other.amount))
  const [least, most] = [ordered[0], ordered[ordered.length - 1]]
  const loans = amounts.filter(({ benefit_type }) => benefit_type === 'loan').length
  const repay = loans === 0 ? '' : loans === amounts.length ? ', as a loan' : ', some of it a loan'
  if (Number(least.amount) === Number(most.amount)) return amountWords(most) + repay
  const range = amounts.every(({ amount_type }) => amount_type === 'exact')
    ? `${money(least.amount, least.currency)} to ${amountWords(most)}`
    : amountWords({ ...most, amount_type: 'up_to' })
  return `${range}${repay}, depending on your situation`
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
