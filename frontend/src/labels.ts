import type { ListedScheme } from './services/api'

/**
 * The words a student sees for the API's codes. `Record` needs every code, so a new one in the API
 * stops the build until someone gives it a name.
 */
export const JURISDICTIONS: Record<ListedScheme['jurisdiction'], string> = {
  ROI: 'Republic of Ireland',
  NI: 'Northern Ireland',
}

export const CATEGORIES: Record<ListedScheme['category'], string> = {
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

export const COLLEGES: Record<ListedScheme['may_fit']['college'][number], string> = {
  ucd: 'UCD (University College Dublin)',
  qub: "Queen's University Belfast",
  other: 'Another college or university',
}

export const LEVELS: Record<ListedScheme['may_fit']['study_level'][number], string> = {
  undergraduate: 'Undergraduate',
  postgraduate: 'Postgraduate',
}
