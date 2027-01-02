/** The list with its filters, and the page for one scheme. */
import { screen, within } from '@testing-library/react'
import { expect, test, vi } from 'vitest'
import type { ListedScheme, Requirement, SchemeDetail, Version } from '../../services/api'
import { heading, network, open } from '../../testing'
import { EMAIL } from '../../notice'
import type { Kind } from '../../kinds'
import { NO_FILTERS, applyFilters, matchesSearch, place, type Filters } from './filters'

const GRANT: ListedScheme = {
  id: 'SCH-A',
  name: 'Cothrom na Féinne Grant',
  description: 'Money for a student’s rent.',
  provider: 'Provider A',
  jurisdiction: 'ROI',
  category: 'government_grant',
  benefit_type: 'grant',
  discretionary: false,
  repayable: false,
  years: ['2026-27'],
  published: true,
  windows: [
    {
      applies_to: 'Everyone',
      status: 'closed',
      opens_on: '2026-04-01',
      closes_on: '2026-11-05',
      missing: {},
    },
  ],
  may_fit: { college: ['ucd', 'other'], study_level: ['undergraduate'] },
  amounts: [],
  amounts_note: null,
}
const BURSARY: ListedScheme = {
  ...GRANT,
  id: 'SCH-B',
  name: "Queen's Bursary",
  description: 'Paid to a parent.',
  jurisdiction: 'NI',
  category: 'bursary',
  windows: [],
  may_fit: { college: ['qub'], study_level: ['undergraduate', 'postgraduate'] },
}
const BOTH = [GRANT, BURSARY]

test.each([
  ['', true],
  ['   ', true],
  ['feinne', true],
  ['FÉINNE rent', true],
  ['grants', true],
  ['students', true],
  ['republic', true],
  ['(grant)', true],
  ['grant loan', false], // every word has to be there
])('searching the grant for "%s" gives %s', (search, isFound) => {
  expect(matchesSearch(GRANT, search)).toBe(isFound)
})

test('a search looks at the start of words, and forgives plurals and apostrophes', () => {
  expect(matchesSearch(BURSARY, 'rent')).toBe(false) // not "parent"
  expect(matchesSearch(BURSARY, 'bursaries')).toBe(true)
  expect(matchesSearch(BURSARY, 'queens')).toBe(true)
  expect(matchesSearch(BURSARY, 'Queen’s')).toBe(true)
})

test.each<[Partial<Filters>, ListedScheme[]]>([
  [{}, BOTH],
  [{ jurisdiction: 'ROI' }, [GRANT]],
  [{ college: 'qub' }, [BURSARY]],
  [{ level: 'postgraduate' }, [BURSARY]],
  [{ level: 'undergraduate' }, BOTH],
  [{ status: 'closed' }, [GRANT]],
  [{ status: 'now' }, []], // no dates recorded isn't the same as open
  [{ onlySaved: true }, [BURSARY]],
  [{ college: 'qub', jurisdiction: 'ROI' }, []],
])('the filters %o combine', (chosen, expected) => {
  expect(found(chosen)).toEqual(expected.map(({ id }) => id).toSorted())
})

test('a kind of support works together with a search', () => {
  expect(found({}, 'award')).toEqual(['SCH-B'])
  expect(found({ search: 'queens' }, 'award')).toEqual(['SCH-B'])
  expect(found({ search: 'queens' }, 'grant')).toEqual([])
})

function found(chosen: Partial<Filters>, kind: Kind | null = null) {
  const filters = { ...NO_FILTERS, ...chosen, kind }
  const shown = applyFilters(place(BOTH, '2026-12-30'), filters, new Set(['SCH-B']))
  return shown.map(({ scheme }) => scheme.id).toSorted()
}

test('the next closing date comes first, then no date, then what has closed', () => {
  const closing = (id: string, closes_on: string | null, status: 'open' | 'closed') => ({
    ...GRANT,
    id,
    name: id,
    windows: [{ ...GRANT.windows[0], status, closes_on }],
  })
  const schemes = [
    closing('closed', '2026-11-05', 'closed'),
    BURSARY,
    closing('may', '2027-05-31', 'open'),
    closing('january', '2027-01-06', 'open'),
  ]
  const order = (sort: Filters['sort']) =>
    applyFilters(place(schemes, '2026-12-30'), { ...NO_FILTERS, sort }).map(
      ({ scheme }) => scheme.id,
    )
  expect(order('closing')).toEqual(['january', 'may', 'SCH-B', 'closed'])
  expect(order('name')).toEqual(['closed', 'january', 'may', 'SCH-B'])
})

const CONDITION: Requirement = {
  id: 'full_time',
  kind: 'condition',
  plain_english: 'You study full-time.',
  basis: 'official',
  source: { id: 'SRC-A', title: 'Who can apply', url: 'https://example.org/who' },
  locator: 'Who can apply',
  quote: 'Full-time students can apply.',
  note: null,
}
const { basis, source, locator } = CONDITION
const fact = (name: string, quote: string) => ({ fact: name, basis, source, locator, quote })
const YEAR: Version = {
  year: '2026-27',
  valid_from: null,
  valid_to: null,
  application_method: 'Apply online.',
  application_url: 'https://example.org/apply',
  required_documents: null,
  closes_rule: null,
  late_applications: null,
  apply_early_note: null,
  other_funding_note: null,
  windows: GRANT.windows,
  amounts: [
    {
      component: 'Band 1',
      amount: '1818.44',
      amount_type: 'exact',
      currency: 'EUR',
      benefit_type: 'grant',
      paid_to: 'student',
      frequency: 'per_academic_year',
      calculation_note: null,
      effective_from: '2026-08-01',
      effective_to: '2027-07-31',
    },
  ],
  amounts_note: null,
  missing: {},
  rules: [
    {
      claimant: 'student',
      rule: {
        kind: 'all',
        items: [
          CONDITION,
          {
            kind: 'any',
            items: [
              {
                ...CONDITION,
                id: 'citizen',
                plain_english: 'You’re an Irish citizen.',
                quote: 'q2',
              },
              {
                ...CONDITION,
                id: 'refugee',
                kind: 'exception',
                plain_english: 'Refugees.',
                note: { basis, source, locator, text: 'Ask first.', quote: 'q14' },
                quote: 'q3',
              },
            ],
          },
        ],
      },
    },
  ],
  facts: [
    fact('description', 'q4'),
    fact('valid', 'q5'),
    fact('amount.Band 1.2026-08-01', 'q6'),
    fact('window.Everyone', 'q7'),
    fact('application.opens', 'q8'),
    fact('application.method', 'q9'),
    fact('application.other_funding_note', 'q10'),
    fact('rule.full_time.increase', 'q11'),
    fact('something.new', 'q12'),
  ],
  verified_on: '2026-12-25',
  published: true,
}
const DETAIL: SchemeDetail = {
  ...GRANT,
  year_basis: 'academic_year',
  official_url: 'https://example.org',
  relationships: [
    {
      ...fact('', 'q13'),
      relation_type: 'stacks_with',
      note: 'You can get both.',
      related_scheme_id: 'SCH-B',
      related_scheme_name: "Queen's Bursary",
    },
  ],
  versions: [YEAR],
  sources: [{ ...source, last_checked_on: '2026-12-24' }],
}

function answerWith(detail = DETAIL) {
  network.mockImplementation(async (address) =>
    Response.json(address === '/api/v1/schemes' ? BOTH : detail),
  )
}
const names = () => screen.queryAllByRole('heading', { level: 3 }).map((item) => item.textContent)
const headings = () => screen.getAllByRole('heading', { level: 2 }).map((item) => item.textContent)

test('filters work without the network or the address, and survive a visit to a scheme', async () => {
  answerWith()
  const { user, router } = open('/schemes')
  await heading('All 2 schemes')
  screen.getByText('Showing 2 of 2 schemes.')
  await user.selectOptions(screen.getByLabelText('Your college'), 'UCD (University College Dublin)')
  await user.type(screen.getByLabelText('Search schemes'), 'grant')
  screen.getByText('Showing 1 of 2 schemes.')
  expect(names()).toEqual(['Cothrom na Féinne Grant'])
  expect(headings()).toContain('Closed this year')
  expect(network).toHaveBeenCalledTimes(1)

  await user.click(screen.getByRole('link', { name: 'Cothrom na Féinne Grant' }))
  await heading('Cothrom na Féinne Grant')
  await user.click(within(screen.getByRole('main')).getByRole('link', { name: 'All schemes' }))
  await heading('All 2 schemes')
  expect(names()).toEqual(['Cothrom na Féinne Grant'])
  const { pathname, search, hash, state } = router.state.location
  expect([pathname, search, hash, state]).toEqual(['/schemes', '', '', null])

  await user.type(screen.getByLabelText('Search schemes'), 'zebra')
  screen.getByText(/^No scheme matches\. .* Your college may know more\.$/)
  await user.click(screen.getByRole('button', { name: 'Clear filters' }))
  expect(names()).toHaveLength(2)
})

test('the type is part of the address, so a list of one kind can be opened and shared', async () => {
  answerWith()
  const { user, router } = open('/schemes?type=scholarships')
  await heading('All 2 schemes')
  expect(names()).toEqual(["Queen's Bursary"])
  const type = screen.getByLabelText('Type')
  // Only the kinds in the list are offered.
  expect(
    within(type)
      .getAllByRole('option')
      .map((kind) => kind.textContent),
  ).toEqual(['All types', 'Grants', 'Scholarships'])

  // The way back from a scheme keeps it.
  await user.click(screen.getByRole('link', { name: "Queen's Bursary" }))
  await heading('Cothrom na Féinne Grant') // the test's API has one scheme
  await user.click(within(screen.getByRole('main')).getByRole('link', { name: 'All schemes' }))
  await heading('All 2 schemes')
  expect(router.state.location.search).toBe('?type=scholarships')

  const calls = network.mock.calls.length
  await user.click(screen.getByRole('button', { name: 'Grants' }))
  expect(router.state.location.search).toBe('?type=grants')
  expect(names()).toEqual(['Cothrom na Féinne Grant'])
  await user.click(screen.getByRole('button', { name: 'Grants' })) // again, to turn it off
  expect(router.state.location.search).toBe('')
  expect(names()).toHaveLength(2)
  expect(network).toHaveBeenCalledTimes(calls)
})

test('a type that doesn’t exist shows everything', async () => {
  answerWith()
  open('/schemes?type=toString')
  await heading('All 2 schemes')
  expect(names()).toHaveLength(2)
})

test('the button for more filters says how many are on, even when they’re folded', async () => {
  answerWith()
  const { user } = open('/schemes')
  const button = await screen.findByRole('button', { name: 'More filters' })
  expect(button.getAttribute('aria-expanded')).toBe('false')
  await user.click(button)
  expect(button.getAttribute('aria-expanded')).toBe('true')

  await user.selectOptions(screen.getByLabelText('Your college'), 'UCD (University College Dublin)')
  await user.selectOptions(screen.getByLabelText('Provider is in'), 'Republic of Ireland')
  await user.selectOptions(screen.getByLabelText('Status'), 'Closed') // in view, so not counted
  await user.click(button)
  expect(button.textContent).toBe('More filters (2 on)')
  expect(button.getAttribute('aria-expanded')).toBe('false')
})

test('a saved scheme can be found again, and is kept nowhere but in the tab', async () => {
  answerWith()
  const stored = vi.spyOn(Storage.prototype, 'setItem')
  const { user } = open('/schemes')
  await user.click(await screen.findByRole('button', { name: 'Saved 0' }))
  screen.getByText('Nothing saved yet. What you save lasts until you close this tab.')
  await user.click(screen.getByRole('button', { name: 'Clear filters' }))

  await user.click(screen.getByRole('button', { name: "Save Queen's Bursary" }))
  await user.click(screen.getByRole('button', { name: 'Saved 1' }))
  expect(names()).toEqual(["Queen's Bursary"])

  // The scheme's own page has the same button.
  await user.click(screen.getByRole('button', { name: 'Saved 1' }))
  await user.click(screen.getByRole('link', { name: 'Cothrom na Féinne Grant' }))
  await heading('Cothrom na Féinne Grant')
  const save = screen.getByRole('button', { name: 'Save Cothrom na Féinne Grant' })
  expect(save.getAttribute('aria-pressed')).toBe('false')
  await user.click(save)
  expect(save.getAttribute('aria-pressed')).toBe('true')
  expect(stored).not.toHaveBeenCalled()
  expect(document.cookie).toBe('')
})

test('a scheme’s page has its rules, amounts, dates and sources', async () => {
  answerWith()
  open('/schemes/SCH-A')
  await heading('Cothrom na Féinne Grant')
  expect(network.mock.calls[0][0]).toBe('/api/v1/schemes/SCH-A')
  expect(headings()).toEqual(['Next steps', 'Who can get it', 'What it pays'])
  screen.getByText('or 1 other way')
  within(screen.getByText('Possible exception: Refugees.')).getByText('Ask first.')
  screen.getByText('€1,818.44 a year')
  screen.getByText('Closed 5 November')
  screen.getByText(
    'An AI assistant (Claude) wrote this from them, and checked it on 25 December 2026',
  )
  screen.getByText('Last checked on 24 December 2026')
  const apply = screen.getByRole('link', { name: 'Go to example.org (opens in a new tab)' })
  expect(apply.getAttribute('href')).toBe('https://example.org/apply')
  const related = screen.getByRole('link', { name: "Queen's Bursary" })
  expect(related.getAttribute('href')).toBe('/schemes/SCH-B')
  const report = screen.getByRole('link', { name: EMAIL })
  expect(report.getAttribute('href')).toBe(
    `mailto:${EMAIL}?subject=Mistake%3A%20Cothrom%20na%20F%C3%A9inne%20Grant`,
  )
})

test('rates that depend on the distance to college are one table', async () => {
  const rate = (component: string, amount: string, calculation_note: string) => ({
    ...YEAR.amounts[0],
    component,
    amount,
    calculation_note,
  })
  const amounts = [
    rate('Band 1, home 30 km or more from college', '4839.78', 'Far.'),
    rate('Band 1, home under 30 km from college', '1818.44', 'Near.'),
  ]
  answerWith({ ...DETAIL, versions: [{ ...YEAR, amounts }] })
  open('/schemes/SCH-A')
  const row = within(await screen.findByRole('row', { name: /^Band 1/ }))
  expect(row.getAllByRole('cell').map((cell) => cell.textContent)).toEqual([
    '€1,818.44',
    '€4,839.78',
  ])
  screen.getByText('Far.')
  screen.getByText('Near.')
})

test('another year is on the same page, under its own heading', async () => {
  const other = { ...YEAR, year: '2025-26', application_method: 'Another way.' }
  answerWith({ ...DETAIL, versions: [YEAR, other] })
  open('/schemes/SCH-A')
  await heading('Cothrom na Féinne Grant')
  expect(headings()).toEqual([
    'Next steps',
    'Who can get it',
    'What it pays',
    'Academic year 2025-26',
    'Who can get it',
    'What it pays',
  ])
  screen.getByText('Apply online.')
  screen.getByText('Another way.')
  // A screen reader can jump between the parts, so no two may have the same name.
  const parts = screen.getAllByRole('region').map((part) => part.getAttribute('aria-label'))
  expect(parts).toContain('What it pays, Academic year 2025-26')
  expect(new Set(parts).size).toBe(parts.length)
})

test('every recorded quote can be shown, even one of a kind the page doesn’t know', async () => {
  answerWith({ ...DETAIL, versions: [{ ...YEAR, other_funding_note: 'Tell them.' }] })
  open('/schemes/SCH-A')
  await heading('Cothrom na Féinne Grant')
  for (const quote of [
    'Full-time students can apply.',
    ...Array.from({ length: 12 }, (_, n) => `q${n + 2}`),
  ])
    expect(screen.getAllByText(quote)).toHaveLength(1)
})

test('a scheme that doesn’t exist leads to the list', async () => {
  vi.spyOn(console, 'error').mockImplementation(() => {})
  network.mockResolvedValueOnce(new Response('{}', { status: 404 }))
  open('/schemes/SCH-NOPE')
  await heading(/can't find that/)
  screen.getByRole('link', { name: 'See every scheme' })
  expect(screen.queryByRole('button', { name: 'Try again' })).toBeNull()
})

test.each([
  ['TCD', 'Sizarship (Trinity)'],
  ['lone parent', 'Money for childcare'],
  ['adhd', 'Fund for Students with Disabilities'],
  ['skint', 'Hardship fund'],
  ['digs', 'Rent Tax Credit'],
])('a search for “%s” finds “%s”', (search, name) => {
  expect(matchesSearch({ ...GRANT, name, description: '' }, search)).toBe(true)
  expect(matchesSearch({ ...GRANT, name: 'Rowing Prize', description: '' }, search)).toBe(false)
})
