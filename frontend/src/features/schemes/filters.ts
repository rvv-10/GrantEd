import { CATEGORIES, JURISDICTIONS } from '../../labels'
import type { ListedScheme } from '../../services/api'
import { isClosed } from '../../words'

/** '' means "any". */
export type Filters = {
  search: string
  category: ListedScheme['category'] | ''
  jurisdiction: ListedScheme['jurisdiction'] | ''
  college: ListedScheme['may_fit']['college'][number] | ''
  level: ListedScheme['may_fit']['study_level'][number] | ''
  hideClosed: boolean
}

export const NO_FILTERS: Filters = {
  search: '',
  category: '',
  jurisdiction: '',
  college: '',
  level: '',
  hideClosed: false,
}

/** How many are on, apart from the search box, which is always in view. */
export function countOn(filters: Filters): number {
  return Object.values({ ...filters, search: '' }).filter(Boolean).length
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

/** Every word has to start a word of the scheme, so "rent" doesn't find "parent". */
export function matchesSearch(scheme: ListedScheme, search: string): boolean {
  const { name, description, provider, category, jurisdiction } = scheme
  const text = [name, description, provider, CATEGORIES[category], JURISDICTIONS[jurisdiction]]
  const found = words(text.join(' '))
  const isFound = (term: string) => found.some((word) => word.startsWith(term))
  return words(search.replace(/\b(lone|single) parents?\b/i, 'childcare'))
    .map(singular)
    .every((term) => isFound(term) || (Object.hasOwn(ALSO, term) && isFound(ALSO[term])))
}

export function applyFilters(schemes: ListedScheme[], filters: Filters): ListedScheme[] {
  const { search, category, jurisdiction, college, level, hideClosed } = filters
  return schemes.filter(
    (scheme) =>
      matchesSearch(scheme, search) &&
      (!category || scheme.category === category) &&
      (!jurisdiction || scheme.jurisdiction === jurisdiction) &&
      (!college || scheme.may_fit.college.includes(college)) &&
      (!level || scheme.may_fit.study_level.includes(level)) &&
      !(hideClosed && isClosed(scheme)),
  )
}
