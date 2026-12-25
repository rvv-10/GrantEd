/** Shared by the tests: the whole site as a student uses it, with only the network replaced. */
import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter } from 'react-router'
import { RouterProvider } from 'react-router/dom'
import { afterEach, beforeEach, vi } from 'vitest'
import { routes } from './routes'

export const network = vi.fn<typeof fetch>()

beforeEach(() => {
  network.mockReset()
  vi.stubGlobal('fetch', network)
  vi.stubGlobal('scrollTo', () => {}) // jsdom has no scrolling
})
afterEach(cleanup)

export function open(address: string) {
  const router = createMemoryRouter(routes, { initialEntries: [address] })
  render(<RouterProvider router={router} />)
  return { user: userEvent.setup(), router }
}

export const heading = (name: string | RegExp) => screen.findByRole('heading', { level: 1, name })
