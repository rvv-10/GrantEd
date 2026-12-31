/** What only Caddy does, so these need the containers: E2E_SITE=http://localhost:8080 */
import { expect, test } from '@playwright/test'
import { expectNoKnownProblems } from './steps.ts'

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

test('the packages’ licences are published with the site', async ({ request }) => {
  const licences = await (await request.get('/licences.md')).text()
  for (const name of ['react', 'react-dom', 'react-router', '@fontsource-variable/geologica']) {
    expect(licences).toContain(`## ${name} - `)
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

test('the admin page needs the password, however its address is written', async ({ request }) => {
  for (const path of [
    '/admin',
    '/ADMIN/',
    '/%61dmin',
    '/api/v1/admin/review',
    '/api/v1/%61dmin/review',
    '/api/v1//admin/review',
  ]) {
    expect((await request.get(path)).status(), path).toBe(401)
  }
})

test.describe('with the admin password', () => {
  const password = process.env.E2E_ADMIN_PASSWORD
  test.skip(!password, 'needs the containers’ admin password')
  test.use({ httpCredentials: { username: 'admin', password: password ?? '' } })

  test('the admin page shows every record', async ({ page }) => {
    await page.goto('/admin')
    await expect(page.getByRole('heading', { level: 1 })).toHaveText('Research review')
    const records = page.getByRole('table', { name: 'All records' })
    await expect(records.getByRole('row', { name: /Rent Tax Credit/ })).toHaveCount(2)
    await expectNoKnownProblems(page)
  })
})
