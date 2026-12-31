import type { ListedScheme } from './services/api'

export type Kind = 'grant' | 'loan' | 'award' | 'fund' | 'support' | 'tax'

/** The six kinds of support a student sees. `slug` is what's in the address of a filtered list. */
export const KINDS: Record<Kind, { name: string; one: string; about: string; slug: string }> = {
  grant: { name: 'Grants', one: 'Grant', about: 'You keep it', slug: 'grants' },
  loan: { name: 'Loans', one: 'Loan', about: 'You repay it', slug: 'loans' },
  award: {
    name: 'Scholarships',
    one: 'Scholarship or bursary',
    about: 'Not only for high achievers',
    slug: 'scholarships',
  },
  fund: {
    name: 'Hardship funds',
    one: 'Hardship fund',
    about: 'When money runs short',
    slug: 'hardship-funds',
  },
  support: {
    name: 'Disability support',
    one: 'Disability support',
    about: 'For extra study costs',
    slug: 'disability-support',
  },
  tax: { name: 'Tax relief', one: 'Tax relief', about: 'Lowers a tax bill', slug: 'tax-relief' },
}

/** The kind in an address such as /schemes?type=loans. Null if there's none, or it isn't one. */
export function kindFrom(slug: string | null): Kind | null {
  return KIND_CODES.find((kind) => KINDS[kind].slug === slug) ?? null
}

export const KIND_CODES = Object.keys(KINDS) as Kind[]
/** Every loan is Northern Irish, and GrantEd is open only in the Republic for now (ADR 0011). */
export const OPEN_KINDS = KIND_CODES.filter((kind) => kind !== 'loan')

/** `Record` needs every category, so a new one in the API stops the build until it has a kind. */
const KIND_OF: Record<ListedScheme['category'], Kind> = {
  government_grant: 'grant',
  government_loan: 'loan',
  tax_relief: 'tax',
  hardship: 'fund',
  bursary: 'award',
  scholarship: 'award',
  disability: 'support',
  accommodation: 'grant',
  charitable: 'award',
}

export function kindOf({ category }: { category: ListedScheme['category'] }): Kind {
  return KIND_OF[category]
}
