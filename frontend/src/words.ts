import type { Amount, Window } from './services/api'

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
      return 'Dates not given: check with the provider'
  }
}

/** One line for the top of a card. With several windows, the dates themselves are listed below. */
export function deadline(windows: Window[]): string {
  if (windows.length === 0) return 'Dates not given: check with the provider'
  const each = new Set(windows.map(windowWords))
  if (each.size === 1) return [...each][0]
  const has = (status: Window['status']) => windows.some((window) => window.status === status)
  if (has('open')) return 'Open, with more than one closing date'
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
