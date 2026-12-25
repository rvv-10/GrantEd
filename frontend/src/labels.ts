import type { SchemeSummary } from './services/api'

/**
 * The words a student sees for the API's codes. `Record` needs every code, so a new one in the API
 * stops the build until someone gives it a name.
 */
export const JURISDICTIONS: Record<SchemeSummary['jurisdiction'], string> = {
  ROI: 'Republic of Ireland',
  NI: 'Northern Ireland',
}

export const CATEGORIES: Record<SchemeSummary['category'], string> = {
  government_grant: 'Government grant',
  government_loan: 'Government loan',
  tax_relief: 'Tax credit or relief',
  hardship: 'Hardship fund',
  bursary: 'Bursary',
  scholarship: 'Scholarship',
  disability: 'Disability support',
  accommodation: 'Accommodation',
  charitable: 'Charity',
}
