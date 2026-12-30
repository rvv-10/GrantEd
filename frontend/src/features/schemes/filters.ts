import { CATEGORIES, JURISDICTIONS } from '../../labels'
import type { ListedScheme } from '../../services/api'
import { kindOf, type Kind } from '../../kinds'
import { mainWindow, standing, type Standing, type State } from '../../words'

/** '' means "any". */
export type Filters = {
  search: string
  kind: Kind | null
  status: State | ''
  sort: 'soonest' | 'closing' | 'name'
  onlySaved: boolean
  jurisdiction: ListedScheme['jurisdiction'] | ''
  college: ListedScheme['may_fit']['college'][number] | ''
  level: ListedScheme['may_fit']['study_level'][number] | ''
}

export const NO_FILTERS: Filters = {
  search: '',
  kind: null,
  status: '',
  sort: 'soonest',
  onlySaved: false,
  jurisdiction: '',
  college: '',
  level: '',
}

/** How many are on behind "More filters", which hides them. */
export function countHidden({ jurisdiction, college, level }: Filters): number {
  return [jurisdiction, college, level].filter(Boolean).length
}

/** Small letters, no accents or apostrophes: “Féinne” is found by "feinne". */
function words(text: string): string[] {
  const plain = text.normalize('NFD').replace(/[\u0300-\u036f'’]/g, '')
  return plain.toLowerCase().match(/[a-z0-9]+/g) ?? []
}

/** "bursaries" should find a bursary, and "grants" a grant. */
function singular(word: string): string {
  return word.length < 4 ? word : word.replace(/ies$/, 'y').replace(/s$/, '')
}

/** What students type, and the start of the word our schemes use for it. */
const ALSO: Record<string, string> = {
  accommodation: 'rent',
  adhd: 'disabilit',
  autism: 'disabilit',
  autistic: 'disabilit',
  broke: 'hardship',
  dig: 'rent', // “digs”, without the s
  disabled: 'disabilit',
  dyslexia: 'disabilit',
  dyslexic: 'disabilit',
  dyspraxia: 'disabilit',
  emergency: 'hardship',
  housing: 'rent',
  kid: 'childcare',
  mature: 'adult',
  mu: 'maynooth',
  nuim: 'maynooth',
  skint: 'hardship',
  tcd: 'trinity',
  tud: 'technological',
}

type Searched = Pick<
  ListedScheme,
  'name' | 'description' | 'provider' | 'category' | 'jurisdiction'
>

/** Every word has to start a word of the scheme, so "rent" doesn't find "parent". */
export function matchesSearch(scheme: Searched, search: string): boolean {
  const { name, description, provider, category, jurisdiction } = scheme
  const text = [name, description, provider, CATEGORIES[category], JURISDICTIONS[jurisdiction]]
  const found = words(text.join(' '))
  const isFound = (term: string) => found.some((word) => word.startsWith(term))
  return words(search.replace(/\b(lone|single) parents?\b/i, 'childcare'))
    .map(singular)
    .every((term) => isFound(term) || (Object.hasOwn(ALSO, term) && isFound(ALSO[term])))
}

/** What the filters need. Results have no `may_fit`, because the engine has already judged them. */
export type Filterable = Searched & { id: string; may_fit?: ListedScheme['may_fit'] }
export type Placed<Scheme extends Filterable = ListedScheme> = {
  scheme: Scheme
  standing: Standing
  closes: string | null
}

/** Each scheme with where it is in its year, which the filters, the order and the cards all need. */
export function place(schemes: ListedScheme[], now: string): Placed[] {
  return schemes.map((scheme) => ({
    scheme,
    standing: standing(scheme, scheme.years[0], now),
    closes: mainWindow(scheme.windows)?.closes_on ?? null,
  }))
}

export function applyFilters<Item extends Placed<Filterable>>(
  placed: Item[],
  filters: Filters,
  saved: ReadonlySet<string> = new Set(),
): Item[] {
  const { search, kind, status, sort, onlySaved, jurisdiction, college, level } = filters
  const shown = placed.filter(
    ({ scheme, standing: { state } }) =>
      matchesSearch(scheme, search) &&
      (!kind || kindOf(scheme) === kind) &&
      (!status || state === status) &&
      (!onlySaved || saved.has(scheme.id)) &&
      (!jurisdiction || scheme.jurisdiction === jurisdiction) &&
      (!college || scheme.may_fit?.college.includes(college)) &&
      (!level || scheme.may_fit?.study_level.includes(level)),
  )
  if (sort === 'name') {
    return shown.toSorted((one, other) => one.scheme.name.localeCompare(other.scheme.name))
  }
  // What has closed is no use to someone in a hurry, so it goes last. So does a missing date.
  const order = ({ standing: { state }, closes }: Item) =>
    `${Number(state === 'closed')}${closes ?? '9'}`
  return shown.toSorted((one, other) => order(one).localeCompare(order(other)))
}
