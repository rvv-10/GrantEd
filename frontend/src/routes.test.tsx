/** The whole site as a student uses it: real pages and router, with only the network replaced. */
import { cleanup, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter } from 'react-router'
import { RouterProvider } from 'react-router/dom'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import { routes } from './routes'
import type { SchemeSummary } from './services/api'

const FUND: SchemeSummary = {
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
}

const network = vi.fn<typeof fetch>()

beforeEach(() => {
  network.mockReset()
  vi.stubGlobal('fetch', network)
  vi.stubGlobal('scrollTo', () => {}) // jsdom has no scrolling
})
afterEach(cleanup)

function open(address: string) {
  const router = createMemoryRouter(routes, { initialEntries: [address] })
  render(<RouterProvider router={router} />)
  return userEvent.setup()
}

const heading = (name: string | RegExp) => screen.findByRole('heading', { level: 1, name })

test('the home page needs no data and leads to the schemes', async () => {
  network.mockResolvedValue(Response.json([FUND]))
  const user = open('/')
  await heading(/more than grants/i)
  expect(network).not.toHaveBeenCalled()

  await user.click(screen.getByRole('link', { name: 'Browse the schemes' }))
  await heading('Schemes')
  expect(network.mock.calls[0][0]).toBe('/api/v1/schemes')
  screen.getByRole('heading', { level: 2, name: 'Example Fund' })
  screen.getByText('Hardship fund, Republic of Ireland')
})

test('a page change moves focus to the new heading and changes the title', async () => {
  network.mockResolvedValue(Response.json([FUND]))
  const user = open('/')
  await heading(/more than grants/i)
  expect(document.body).toBe(document.activeElement) // not on the first page

  await user.click(screen.getByRole('link', { name: 'Schemes' }))
  const title = await heading('Schemes')
  await waitFor(() => expect(document.activeElement).toBe(title))
  expect(document.title).toBe('Schemes | GrantEd')
})

test('loading is announced, and the old page stays until the new one is ready', async () => {
  let answer: (response: Response) => void = () => {}
  network.mockReturnValue(new Promise((resolve) => (answer = resolve)))
  const user = open('/')
  await heading(/more than grants/i)
  expect(screen.getByRole('status').textContent).toBe('')

  await user.click(screen.getByRole('link', { name: 'Schemes' }))
  await waitFor(() => expect(screen.getByRole('status').textContent).toBe('Loading…'))
  await heading(/more than grants/i)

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
  screen.getByText('2 schemes, in alphabetical order.')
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
  screen.getByRole('link', { name: 'GrantEd' }) // the header is still there
})

test('trying again works without reloading, and focus follows', async () => {
  vi.spyOn(console, 'error').mockImplementation(() => {})
  network.mockResolvedValueOnce(new Response('{}', { status: 503 }))
  network.mockResolvedValueOnce(Response.json([FUND]))
  const user = open('/schemes')
  await user.click(await screen.findByRole('button', { name: 'Try again' }))
  const title = await heading('Schemes')
  await waitFor(() => expect(document.activeElement).toBe(title))
})

test('an unknown address gets a helpful page', async () => {
  open('/nonsense')
  await heading(/can’t find that page/i)
  expect(network).not.toHaveBeenCalled()
})
