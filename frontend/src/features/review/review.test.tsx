/** The admin page: every record's status, and the official pages that changed. */
import { screen, within } from '@testing-library/react'
import { expect, test } from 'vitest'
import type { RecordStatus, Review } from '../../services/api'
import { heading, network, open } from '../../testing'

const VERIFIED: RecordStatus = {
  scheme_id: 'SCH-A',
  name: 'Grant A',
  provider: 'Provider A',
  year: '2026-27',
  verification_status: 'verified',
  publication_status: 'unpublished',
  verified_on: '2026-12-25',
  verified_by: 'claude',
  published_on: null,
  sources: 3,
  oldest_check: '2026-12-23',
  under_review: [],
  needs_attention: false,
}
const DRAFT: RecordStatus = {
  ...VERIFIED,
  scheme_id: 'SCH-B',
  name: 'Grant B',
  verification_status: 'researching',
  verified_on: null,
  verified_by: null,
  under_review: ['SRC-X'],
  needs_attention: true,
}
const CHANGE: Review['changes'][number] = {
  source_id: 'SRC-X',
  title: 'Income limits',
  url: 'https://example.org/limits',
  checked_on: '2026-12-29',
  checked_before: '2026-12-25',
  change: 'under_review',
  schemes: ['SCH-B'],
}

function show(review: Review) {
  network.mockResolvedValue(Response.json(review))
  open('/admin')
}

test('what needs attention comes first, with the reason', async () => {
  show({ records: [DRAFT, VERIFIED], changes: [CHANGE] })
  await heading('Research review')
  const waiting = screen.getAllByRole('listitem').map((item) => item.textContent)
  expect(waiting).toContain('Grant B, 2026-27: Being researched. SRC-X is under review.')
  expect(waiting.some((text) => text?.includes('Grant A'))).toBe(false)
  expect(network.mock.calls[0][0]).toBe('/api/v1/admin/review')
})

test('every record says who verified it, and if students can see it', async () => {
  show({ records: [DRAFT, VERIFIED], changes: [CHANGE] })
  const records = await screen.findByRole('table', { name: 'All records' })
  const row = within(records).getByRole('row', { name: /Grant A/ })
  expect(row.textContent).toContain('Verified25 December 2026, by Claude')
  expect(row.textContent).toContain('Not published')
  const pages = screen.getByRole('table', { name: 'Official pages that changed' })
  const link = within(pages).getByRole('link', { name: 'Income limits' })
  expect(link.getAttribute('href')).toBe(CHANGE.url)
  expect(pages.textContent).toContain('Not decided yet')
})

test('it says so when there is nothing to do', async () => {
  show({ records: [VERIFIED], changes: [] })
  await heading('Research review')
  screen.getByText(/Nothing\. Every record is verified/)
  screen.getByText('None so far.')
})

test('nothing on the site links to it', async () => {
  network.mockResolvedValue(Response.json([]))
  open('/schemes')
  await heading('Schemes')
  const links = screen.getAllByRole('link').map((link) => link.getAttribute('href'))
  expect(links.length).toBeGreaterThan(2)
  expect(links.some((href) => href?.startsWith('/admin'))).toBe(false)
})
