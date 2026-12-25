/** What only Caddy does, so these need the containers: E2E_SITE=http://localhost:8080 */
import { expect, test } from '@playwright/test'

test.skip(!process.env.E2E_SITE, 'needs the containers')

test('only GrantEd’s own files can run, and the server doesn’t name itself', async ({
  request,
}) => {
  for (const path of ['/', '/assessment', '/api/v1/schemes']) {
    const headers = (await request.get(path)).headers()
    expect(headers['content-security-policy']).toContain("default-src 'none'; script-src 'self'")
    expect(headers['referrer-policy']).toBe('no-referrer')
    expect(headers['server']).toBeUndefined()
  }
})

test('a request far bigger than any set of answers is refused', async ({ request }) => {
  const send = (size: number) =>
    request.post('/api/v1/eligibility/questions', {
      headers: { 'Content-Type': 'application/json' },
      data: '{}' + ' '.repeat(size),
    })
  expect((await send(2_000)).status()).toBe(200)
  expect((await send(100_000)).status()).toBe(413)
})

test('a new release is picked up, and a file that’s gone isn’t answered with a page', async ({
  page,
  request,
}) => {
  const response = await page.goto('/schemes/SCH-ROI-RTC')
  expect(response?.headers()['cache-control']).toBe('no-cache')
  const script = await page.locator('script[src^="/assets/"]').getAttribute('src')
  expect((await request.get(script!)).headers()['cache-control']).toContain('immutable')
  const gone = await request.get('/assets/gone.js')
  expect(gone.status()).toBe(404)
  expect(gone.headers()['cache-control']).toBeUndefined()
})
