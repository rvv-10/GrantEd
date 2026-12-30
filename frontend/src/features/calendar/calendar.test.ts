import { expect, test } from 'vitest'
import type { ListedScheme, Window } from '../../services/api'
import {
  daysIn,
  entriesIn,
  firstMonth,
  isOpenOn,
  monthsFrom,
  nextMilestones,
  shortNames,
  sortByDates,
  yearStart,
} from './calendar'

const TODAY = '2026-12-30'

function scheme(id: string, window: Partial<Window>, more: Partial<ListedScheme> = {}) {
  const windows: Window[] = [
    { applies_to: 'All', status: 'open', opens_on: null, closes_on: null, missing: {}, ...window },
  ]
  return { id, name: id, provider: 'SUSI', category: 'government_grant' as const, windows, ...more }
}

const open = scheme('open', { opens_on: '2026-08-01', closes_on: '2027-05-31' })
const over = scheme('over', { status: 'closed', opens_on: '2026-09-01', closes_on: '2026-10-10' })
const unsure = scheme('unsure', { status: 'check', closes_on: '2027-03-31' })
const always = scheme('always', { status: 'no_dates' })

test('the funding year starts in August, whichever side of New Year it is', () => {
  expect(yearStart('2026-07-31')).toBe('2025-08-01')
  expect(yearStart('2026-08-01')).toBe('2026-08-01')
  expect(yearStart(TODAY)).toBe(yearStart('2027-01-01'))
  const months = monthsFrom('2026-08-01')
  expect(months).toHaveLength(12)
  expect([months[0], months[4], months[5], months[11]]).toEqual([
    '2026-08',
    '2026-12',
    '2027-01',
    '2027-07',
  ])
  expect([daysIn('2026-08-01'), daysIn('2027-08-01')]).toEqual([365, 366])
})

test('a scheme is only open if its opening day is published', () => {
  const { dated, undated } = sortByDates([open, unsure, always, over])
  expect(dated.map(({ id }) => id)).toEqual(['over', 'unsure', 'open']) // by closing day
  expect(undated.map(({ id }) => id)).toEqual(['always'])
  expect(dated.filter((item) => isOpenOn(item, TODAY)).map(({ id }) => id)).toEqual(['open'])
  expect(isOpenOn(dated[2], '2027-05-31')).toBe(true) // the closing day counts
  expect(isOpenOn(dated[2], '2027-06-01')).toBe(false)
})

test('a month lists what opens, closes or stays open in it', () => {
  const { dated } = sortByDates([open, over, unsure])
  const words = (month: string) =>
    entriesIn(dated, month, TODAY).map(({ id, word, day }) => `${id} ${word} ${day}`)
  expect(words('2026-09')).toEqual(['over Opened 2026-09-01', 'open Closes 2027-05-31'])
  expect(words('2026-10')).toEqual(['over Closed 2026-10-10', 'open Closes 2027-05-31'])
  expect(words('2027-03')).toEqual(['unsure Closes 2027-03-31', 'open Closes 2027-05-31'])
  expect(words('2027-06')).toEqual([])
})

test('the first month shown is this one, or the next with something in it', () => {
  const months = monthsFrom('2026-08-01')
  expect(firstMonth(sortByDates([open]).dated, months, '2026-12')).toBe('2026-12')
  expect(firstMonth(sortByDates([unsure]).dated, months, '2026-12')).toBe('2027-03')
  expect(firstMonth([], months, '2026-12')).toBe('2026-12')
})

test('the next dates are in order, and schemes that close together share a line', () => {
  const loan = { category: 'government_loan' as const, provider: 'Student Finance NI' }
  const window = { opens_on: '2026-08-01', closes_on: '2027-05-31' }
  const loans = [scheme('one', window, loan), scheme('two', window, loan)]
  const soon = { status: 'not_open_yet' as const, opens_on: '2027-02-01', closes_on: '2027-03-31' }
  const labels = nextMilestones([...loans, scheme('Bursary', soon), over], TODAY)
  expect(labels.map(({ day, label, to }) => [day, label, to])).toEqual([
    ['2027-02-01', 'Bursary opens', '/schemes/Bursary'],
    ['2027-03-31', 'Bursary closes', '/schemes/Bursary'],
    ['2027-05-31', 'Student Finance NI loans close', '/schemes?type=loans'],
  ])
})

test('a short name never makes two schemes look the same', () => {
  const names = shortNames([
    { id: '1', name: 'SUSI grant (undergraduate)' },
    { id: '2', name: 'SUSI grant (postgraduate)' },
    { id: '3', name: '1916 Bursary (Commemoration)' },
  ])
  expect([...names.values()]).toEqual([
    'SUSI grant (undergraduate)',
    'SUSI grant (postgraduate)',
    '1916 Bursary',
  ])
})
