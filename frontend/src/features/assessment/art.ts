/** What goes with a question on the page. Only looks and small talk: nothing here is a rule. */
import type { PhotoName } from '../../components/Photo'
import type { Question } from '../../services/api'

/** Why we ask, for questions that need no help with answering. */
const WHY: Record<string, string> = {
  college: 'Some funds belong to one college.',
  study_level: 'Some schemes are only for undergraduates.',
  study_mode: 'Several schemes need full-time study.',
  ordinary_residence: 'Your home address, not your term-time one.',
  is_first_year: 'Some scholarships are for new students only.',
  has_disability_affecting_study: 'You never need to say what it is.',
  rent_payer: 'Whoever pays may get tax back.',
}

export function hintFor({ name, hint }: Question): string {
  return [hint && `${hint}.`, WHY[name]].filter(Boolean).join(' ')
}

const PHOTO_OF_QUESTION: Record<string, PhotoName> = {
  study_level: 'mature-dark',
  study_mode: 'deadline-dark',
  ordinary_residence: 'hero-dark',
  has_disability_affecting_study: 'support-dark',
}
const PHOTO_OF_TOPIC: Record<string, PhotoName> = {
  'Your course': 'deadline-dark',
  'About you': 'family-dark',
  'Your household': 'money-dark',
  'Your rent': 'rent-dark',
  'Tax and fees': 'money-dark',
}

export function photoFor(question: Question | undefined): PhotoName {
  if (!question) return 'support-dark'
  return PHOTO_OF_QUESTION[question.name] ?? PHOTO_OF_TOPIC[question.topic] ?? 'campus-dark'
}
