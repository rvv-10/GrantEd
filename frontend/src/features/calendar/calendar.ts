import { kindOf, KINDS } from '../../kinds'
import type { ListedScheme, Result } from '../../services/api'
import { mainWindow } from '../../words'

/** A scheme as the calendar needs it. `opens` is null if the official page doesn't say. */
export type Dated = { id: string; name: string; opens: string | null; closes: string }
type Scheme = Pick<ListedScheme, 'id' | 'name' | 'windows'>

const DAY = 24 * 60 * 60 * 1000

/** The first day of the funding year that `day` is in. Like the academic year, it starts in August. */
export function yearStart(day: string): string {
  const [year, month] = day.split('-').map(Number)
  return `${month >= 8 ? year : year - 1}-08-01`
}

/** Its twelve months, as YYYY-MM. */
export function monthsFrom(start: string): string[] {
  const year = Number(start.slice(0, 4))
  return Array.from({ length: 12 }, (_, i) => {
    const month = ((7 + i) % 12) + 1
    return `${month >= 8 ? year : year + 1}-${String(month).padStart(2, '0')}`
  })
}

export function daysIn(start: string): number {
  return daysBetween(start, `${Number(start.slice(0, 4)) + 1}-08-01`)
}

export function daysBetween(from: string, to: string): number {
  return Math.round((Date.parse(to) - Date.parse(from)) / DAY)
}

export function addDays(day: string, count: number): string {
  return new Date(Date.parse(day) + count * DAY).toISOString().slice(0, 10)
}

/** The schemes with a closing date go on the calendar. The rest are only named. */
export function sortByDates(schemes: Scheme[]): { dated: Dated[]; undated: Scheme[] } {
  const dated: Dated[] = []
  const undated: Scheme[] = []
  for (const scheme of schemes) {
    const window = mainWindow(scheme.windows)
    if (window?.closes_on) {
      const { opens_on: opens, closes_on: closes } = window
      dated.push({ id: scheme.id, name: scheme.name, opens, closes })
    } else undated.push(scheme)
  }
  dated.sort((one, other) => one.closes.localeCompare(other.closes))
  return { dated, undated }
}

/** Without a published opening day, nobody can say it was open: only that it closed. */
export function isOpenOn({ opens, closes }: Dated, day: string): boolean {
  return opens !== null && opens <= day && closes >= day
}

export function isOpenIn({ opens, closes }: Dated, month: string): boolean {
  return (opens ?? closes).slice(0, 7) <= month && closes.slice(0, 7) >= month
}

/** The month to show first: this one, or the next with something in it. */
export function firstMonth(dated: Dated[], months: string[], thisMonth: string): string {
  const coming = months.filter((month) => month >= thisMonth)
  return coming.find((month) => dated.some((item) => isOpenIn(item, month))) ?? thisMonth
}

export type Entry = Dated & { day: string; word: string; isThisMonth: boolean }

/** What matters about each scheme in one month: its opening day, or else its closing day. */
export function entriesIn(dated: Dated[], month: string, today: string): Entry[] {
  return dated
    .filter((item) => isOpenIn(item, month))
    .map((item) => {
      const opensNow = item.opens?.startsWith(month)
      const day = opensNow && item.opens ? item.opens : item.closes
      const word = opensNow
        ? day > today
          ? 'Opens'
          : 'Opened'
        : item.closes < today
          ? 'Closed'
          : 'Closes'
      return { ...item, day, word, isThisMonth: day.startsWith(month) }
    })
    .toSorted(
      (one, other) =>
        Number(other.isThisMonth) - Number(one.isThisMonth) || one.day.localeCompare(other.day),
    )
}

export type Milestone = { day: string; label: string; to: string }
type Provided = Scheme & Pick<ListedScheme, 'provider' | 'category'>

/** The next opening and closing days. A provider's schemes that share one share a line. */
export function nextMilestones(schemes: Provided[], today: string, most = 3): Milestone[] {
  const names = shortNames(schemes)
  const events = new Map<string, { day: string; word: 'open' | 'close'; schemes: Provided[] }>()
  for (const scheme of schemes) {
    const window = mainWindow(scheme.windows)
    for (const [word, day] of [
      ['open', window?.opens_on],
      ['close', window?.closes_on],
    ] as const) {
      if (!day || day <= today) continue
      const key = `${day} ${word} ${scheme.provider}`
      const event = events.get(key) ?? { day, word, schemes: [] }
      event.schemes.push(scheme)
      events.set(key, event)
    }
  }
  return [...events.values()]
    .toSorted((one, other) => one.day.localeCompare(other.day))
    .slice(0, most)
    .map(({ day, word, schemes: [first, ...others] }) => {
      if (others.length === 0) {
        return { day, label: `${names.get(first.id)} ${word}s`, to: `/schemes/${first.id}` }
      }
      const kind = KINDS[kindOf(first)]
      const isOneKind = others.every((other) => kindOf(other) === kindOf(first))
      return {
        day,
        label: `${first.provider} ${isOneKind ? kind.name.toLowerCase() : 'schemes'} ${word}`,
        to: isOneKind ? `/schemes?type=${kind.slug}` : '/schemes',
      }
    })
}

/** Names that are too long beside a bar. The full one is on the scheme's page. */
const SHORT_NAMES: Record<string, string> = {
  'SCH-NI-MAINT': 'Maintenance Loan',
  'SCH-NI-SCL': 'Contribution Loan',
  'SCH-NI-TFL-FEES': 'Fees-only loan',
  'SCH-ROI-UCD-CNF': 'Cothrom na Féinne',
  'SCH-ROI-UCD-THINKAGAIN': 'Think Again',
  'SCH-ROI-UVERSITY': 'Uversity',
}

/** Without what's in brackets, unless two schemes would then look the same. */
export function shortNames(schemes: Pick<ListedScheme, 'id' | 'name'>[]): Map<string, string> {
  const short = (name: string) => name.replace(/^SFNI | \([^)]*\)$/g, '')
  const all = schemes.map(({ name }) => short(name))
  const isUnique = (name: string) => all.indexOf(name) === all.lastIndexOf(name)
  return new Map(
    schemes.map(({ id, name }) => {
      const automatic = isUnique(short(name)) ? short(name) : name.replace(/^SFNI /, '')
      return [id, SHORT_NAMES[id] ?? automatic]
    }),
  )
}

/** One scheme can have a result for the student and one for a parent. The calendar shows it once. */
export function asSchemes(results: Result[]): Scheme[] {
  const once = new Map(results.map((result) => [result.scheme_id, result]))
  return [...once.values()].map(({ scheme_id, name, windows }) => ({
    id: scheme_id,
    name,
    windows,
  }))
}
