/** The list with its filters, and the page for one scheme. */
import { screen, within } from '@testing-library/react'
import { expect, test, vi } from 'vitest'
import type { ListedScheme, Requirement, SchemeDetail, Version } from '../../services/api'
import { heading, network, open } from '../../testing'
import { NO_FILTERS, applyFilters, matchesSearch, type Filters } from './filters'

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
])('searching the grant for "%s" gives %s', (search, found) => {
  expect(matchesSearch(GRANT, search)).toBe(found)
})

test('a search looks at the start of words, and forgives plurals and apostrophes', () => {
  expect(matchesSearch(BURSARY, 'rent')).toBe(false) // not "parent"
  expect(matchesSearch(BURSARY, 'bursaries')).toBe(true)
  expect(matchesSearch(BURSARY, 'queens')).toBe(true)
  expect(matchesSearch(BURSARY, 'Queen’s')).toBe(true)
})

test.each<[Partial<Filters>, ListedScheme[]]>([
  [{}, BOTH],
  [{ category: 'bursary' }, [BURSARY]],
  [{ jurisdiction: 'ROI' }, [GRANT]],
  [{ college: 'qub' }, [BURSARY]],
  [{ level: 'postgraduate' }, [BURSARY]],
  [{ level: 'undergraduate' }, BOTH],
  [{ hideClosed: true }, [BURSARY]], // no dates recorded isn't the same as closed
  [{ college: 'qub', jurisdiction: 'ROI' }, []],
])('the filters %o combine', (chosen, expected) => {
  expect(applyFilters(BOTH, { ...NO_FILTERS, ...chosen })).toEqual(expected)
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
const names = () =>
  screen
    .getAllByRole('heading', { level: 2 })
    .map((item) => item.textContent)
    .filter((name) => !name.startsWith('What’s in this list')) // the last one isn't a scheme

test('filters work without the network or the address, and survive a visit to a scheme', async () => {
  answerWith()
  const { user, router } = open('/schemes')
  await heading('Schemes')
  screen.getByText('2 schemes, in alphabetical order.')
  await user.selectOptions(screen.getByLabelText('Your college'), 'UCD (University College Dublin)')
  await user.type(screen.getByLabelText('Search'), 'grant')
  screen.getByText('Showing 1 of 2 schemes.')
  expect(names()).toEqual(['Cothrom na Féinne Grant'])
  screen.getByText(/Closed on 5 November 2026/)
  expect(network).toHaveBeenCalledTimes(1)

  await user.click(screen.getByRole('link', { name: 'Cothrom na Féinne Grant' }))
  await heading('Cothrom na Féinne Grant')
  await user.click(within(screen.getByRole('main')).getByRole('link', { name: 'All schemes' }))
  await heading('Schemes')
  expect(names()).toEqual(['Cothrom na Féinne Grant'])
  const { pathname, search, hash, state } = router.state.location
  expect([pathname, search, hash, state]).toEqual(['/schemes', '', '', null])

  await user.click(screen.getByRole('button', { name: 'Clear filters' }))
  expect(names()).toHaveLength(2)
})

test('on a narrow screen, the button says how many filters are on, even when they’re folded', async () => {
  answerWith()
  const { user } = open('/schemes')
  const button = await screen.findByRole('button', { name: 'Filters' })
  expect(button.getAttribute('aria-expanded')).toBe('false')
  await user.click(button)
  expect(button.getAttribute('aria-expanded')).toBe('true')

  await user.selectOptions(screen.getByLabelText('Your college'), 'UCD (University College Dublin)')
  await user.click(screen.getByLabelText('Hide schemes that have closed'))
  await user.type(screen.getByLabelText('Search'), 'grant') // always in view, so it isn't counted
  await user.click(button)
  expect(button.textContent).toBe('Filters (2 on)')
  expect(button.getAttribute('aria-expanded')).toBe('false')
})

test('only kinds of support that are listed can be chosen, and no match says what to do', async () => {
  answerWith()
  const { user } = open('/schemes')
  const kinds = within(await screen.findByLabelText('Kind of support')).getAllByRole('option')
  expect(kinds.map((kind) => kind.textContent)).toEqual(['Any', 'Government grant', 'Bursary'])
  await user.type(screen.getByLabelText('Search'), 'zebra')
  screen.getByText(
    'Showing 0 of 2 schemes. Try another word, or fewer filters. Your college may know more.',
  )
})

test('a scheme’s page has its rules, amounts, dates and sources', async () => {
  answerWith()
  open('/schemes/SCH-A')
  await heading('Cothrom na Féinne Grant')
  expect(network.mock.calls[0][0]).toBe('/api/v1/schemes/SCH-A')
  expect(names()).toEqual(['Academic year 2026-27', 'With other schemes', 'Official sources'])
  const [inner] = screen.getAllByText('At least one of these:')
  within(inner.closest('li')!).getByText('Possible exception:')
  within(inner.closest('li')!).getByText('Ask first.')
  screen.getByText('€1,818.44 a year', { selector: 'li strong' })
  screen.getByText('Last checked on 24 December 2026')
  const related = screen.getByRole('link', { name: "Queen's Bursary" })
  expect(related.getAttribute('href')).toBe('/schemes/SCH-B')
})

test('every recorded quote can be shown, even one of a kind the page doesn’t know', async () => {
  answerWith({ ...DETAIL, versions: [{ ...YEAR, other_funding_note: 'Tell them.' }] })
  const { user } = open('/schemes/SCH-A')
  await heading('Cothrom na Féinne Grant')
  expect(screen.queryByText('q4')).toBeNull()
  await user.click(screen.getByLabelText('Show the official words behind everything'))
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
