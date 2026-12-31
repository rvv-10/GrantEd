/** The layout, the schemes list, and what happens when something fails. */
import { screen, waitFor, within } from '@testing-library/react'
import { expect, test, vi } from 'vitest'
import { RENT_RULE } from './pages/howItWorks'
import type { Amount, ListedScheme } from './services/api'
import rentTaxCredit from '../../research/schemes/sch-roi-rtc/2026.yaml?raw'
import { heading, network, open } from './testing'

const FUND: ListedScheme = {
  id: 'SCH-ROI-TEST',
  name: 'Example Fund',
  description: 'Help with everyday costs.',
  provider: 'Example Provider',
  jurisdiction: 'ROI',
  category: 'hardship',
  benefit_type: 'grant',
  discretionary: true,
  repayable: null,
  years: ['2026-27'],
  published: true,
  windows: [],
  may_fit: { college: ['ucd', 'qub', 'other'], study_level: ['undergraduate', 'postgraduate'] },
  amounts: [],
  amounts_note: null,
}

const CREDIT: Amount = {
  component: 'Credit',
  benefit_type: 'tax_credit',
  amount: '1000.00',
  amount_type: 'up_to',
  currency: 'EUR',
  frequency: 'per_tax_year',
  calculation_note: null,
  paid_to: 'claimant',
  effective_from: '2026-01-01',
  effective_to: '2026-12-31',
}

const HOME = /^See what support/
const header = () => within(screen.getByRole('banner'))

test('the home page still works if the schemes can’t be fetched', async () => {
  network.mockRejectedValue(new TypeError('offline'))
  open('/')
  await heading(HOME)
  header().getByRole('link', { name: 'Find my support' })
  expect(screen.queryByText('Does any of this sound like you?')).toBeNull()
  expect(screen.queryByText('The funding year')).toBeNull()
})

test('the home page starts from a student’s situation, and shows only schemes that are out', async () => {
  const rent = { ...FUND, id: 'SCH-ROI-RTC', name: 'Rent Tax Credit', amounts: [CREDIT] }
  network.mockImplementation(async () => Response.json([FUND, rent]))
  const { user } = open('/')
  const situations = await screen.findByRole('region', { name: 'Does any of this sound like you?' })
  expect(within(situations).getAllByRole('heading', { level: 3 })).toHaveLength(1)
  within(situations).getByText('Up to €1,000')
  await user.click(within(situations).getByRole('link', { name: 'I pay rent' }))
  await waitFor(() =>
    expect(network).toHaveBeenLastCalledWith('/api/v1/schemes/SCH-ROI-RTC', expect.anything()),
  )
})

test('the home page leads to the schemes', async () => {
  network.mockImplementation(async () => Response.json([FUND]))
  const { user } = open('/')
  await heading(HOME)

  await user.click(header().getByRole('link', { name: /All schemes/ }))
  await heading('All 1 scheme')
  expect(network.mock.calls[0][0]).toBe('/api/v1/schemes')
  screen.getByRole('heading', { level: 3, name: 'Example Fund' })
  screen.getByText('Hardship fund')
})

test('a page change moves focus to the new heading and changes the title', async () => {
  network.mockImplementation(async () => Response.json([FUND]))
  const { user } = open('/')
  await heading(HOME)
  expect(document.body).toBe(document.activeElement) // not on the first page

  await user.click(header().getByRole('link', { name: /All schemes/ }))
  const title = await heading('All 1 scheme')
  await waitFor(() => expect(document.activeElement).toBe(title))
  expect(document.title).toBe('All schemes | GrantEd')
})

test('loading is announced, and the old page stays until the new one is ready', async () => {
  let answer: (response: Response) => void = () => {}
  network.mockResolvedValueOnce(Response.json([])) // for the home page
  network.mockReturnValue(new Promise((resolve) => (answer = resolve)))
  const { user } = open('/')
  await heading(HOME)
  expect(screen.getByRole('status').textContent).toBe('')

  await user.click(header().getByRole('link', { name: /All schemes/ }))
  await waitFor(() => expect(screen.getByRole('status').textContent).toBe('Loading…'))
  await heading(HOME)

  answer(Response.json([]))
  await heading('Schemes')
  expect(screen.getByRole('status').textContent).toBe('')
})

test('an empty list says why', async () => {
  network.mockResolvedValue(Response.json([]))
  open('/schemes')
  await screen.findByText(/no schemes are published yet/i)
})

test('a scheme that is not published is marked as a preview', async () => {
  network.mockResolvedValue(Response.json([FUND, { ...FUND, id: 'SCH-2', published: false }]))
  open('/schemes')
  await screen.findByText('Preview:')
  screen.getByText('Showing 2 of 2 schemes.')
})

test.each([
  ['no connection', () => Promise.reject(new TypeError('Failed to fetch')), /can't reach/i],
  ['no database', () => Promise.resolve(new Response('{}', { status: 503 })), /isn't available/i],
  ['a refused request', () => Promise.resolve(new Response('{}', { status: 422 })), /went wrong/i],
  ['a page instead of data', () => Promise.resolve(new Response('<html>')), /went wrong/i],
])('%s is explained inside the layout', async (_, response, message) => {
  vi.spyOn(console, 'error').mockImplementation(() => {})
  network.mockImplementation(response)
  open('/schemes')
  await heading(message)
  header().getByRole('link', { name: 'GrantEd' }) // the header is still there
})

test('trying again works without reloading, and focus follows', async () => {
  vi.spyOn(console, 'error').mockImplementation(() => {})
  network.mockResolvedValueOnce(new Response('{}', { status: 503 }))
  network.mockResolvedValueOnce(Response.json([FUND]))
  const { user } = open('/schemes')
  await user.click(await screen.findByRole('button', { name: 'Try again' }))
  const title = await heading('All 1 scheme')
  await waitFor(() => expect(document.activeElement).toBe(title))
})

test('an unknown address gets a helpful page', async () => {
  open('/nonsense')
  await heading(/can’t find that page/i)
  expect(network).not.toHaveBeenCalled()
})

test('the calendar shows what’s open to students everywhere, and nobody’s guess', async () => {
  const day = (days: number) =>
    new Date(Date.now() + days * 24 * 60 * 60 * 1000).toISOString().slice(0, 10)
  const window = {
    applies_to: 'Everyone',
    status: 'open' as const,
    opens_on: day(-9),
    closes_on: day(9),
    missing: {},
  }
  const dated = { ...FUND, windows: [window] }
  const unsure = { ...window, status: 'check' as const, opens_on: null }
  network.mockImplementation(async () =>
    Response.json([
      dated,
      { ...FUND, id: 'SCH-2', name: 'Opening Day Unknown', windows: [unsure] },
      {
        ...dated,
        id: 'SCH-3',
        name: 'One College Award',
        may_fit: { ...FUND.may_fit, college: ['ucd'] },
      },
      { ...FUND, id: 'SCH-4', name: 'Ask Any Time Fund' },
    ]),
  )
  open('/')
  const year = within(await screen.findByRole('region', { name: 'The funding year' }))
  expect(year.getAllByRole('link', { name: /Example Fund/ }).length).toBeGreaterThan(0)
  year.getByRole('link', { name: 'Ask Any Time Fund' })
  expect(year.queryByRole('link', { name: /One College Award/ })).toBeNull()
  const now = within(screen.getByRole('region', { name: 'Open today' }))
  now.getByText('1')
})

test('how it works says who decides, what’s checked and what isn’t here yet', async () => {
  open('/how-it-works')
  await heading('How it works')
  screen.getByText(/An AI assistant wrote each scheme’s page/)
  screen.getByText(/Not here yet: Northern Ireland, SUSI’s part-time grant/)
  expect(network).not.toHaveBeenCalled()
})

test('the example on “How it works” is a real quote from the research', () => {
  expect(rentTaxCredit.replace(/\s+/g, ' ')).toContain(RENT_RULE.quote)
})
