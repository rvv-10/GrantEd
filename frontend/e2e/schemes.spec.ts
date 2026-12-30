import { expect, test } from '@playwright/test'
import { expectNoKnownProblems, openAll, title } from './steps.ts'

test('a student finds a scheme, reads its sources and can go and apply', async ({ page }) => {
  await page.goto('/schemes')
  await page.getByRole('button', { name: 'More filters' }).click()
  await page.getByLabel('Your college').selectOption({ label: "Queen's University Belfast" })
  await expect(page.getByRole('link', { name: /^UCD/ })).toHaveCount(0)
  await page.getByLabel('Type').selectOption({ label: 'Loans' })
  await page.getByLabel('Search schemes').fill('tuition')
  await expectNoKnownProblems(page)

  await page.getByRole('link', { name: 'SFNI Tuition Fee Loan', exact: true }).click()
  await expect(title(page)).toHaveText('SFNI Tuition Fee Loan')
  await expect(page.locator('q').first()).toBeHidden()
  await page.getByText('You study full-time.').click()
  await expect(page.locator('q').filter({ visible: true })).not.toHaveCount(0)
  await expectNoKnownProblems(page)
  await expect(page.getByRole('link', { name: /^Go to studentfinanceni/ })).toHaveAttribute(
    'href',
    /^https:\/\/www\.studentfinanceni\.co\.uk/,
  )

  await page.getByRole('main').getByRole('link', { name: 'All schemes' }).click()
  await expect(page).toHaveURL(/\?type=loans$/) // the filters are still there
  await expect(page.getByLabel('Search schemes')).toHaveValue('tuition')
})

test('every scheme has a page that works', async ({ page, request }) => {
  const schemes: { id: string; name: string }[] = await (
    await request.get('/api/v1/schemes')
  ).json()
  expect(schemes.length).toBeGreaterThan(10)
  test.setTimeout(10_000 + schemes.length * 4_000) // the list keeps growing
  const errors: string[] = []
  page.on('pageerror', (error) => errors.push(error.message))
  page.on('console', (message) => message.type() === 'error' && errors.push(message.text()))
  for (const { id, name } of schemes) {
    await page.goto(`/schemes/${id}`)
    await expect(title(page)).toHaveText(name)
    // The official words are part of the page, so they're checked too.
    await openAll(page)
    await expectNoKnownProblems(page)
  }
  expect(errors).toEqual([])
})

test('on a phone, each group of schemes has the whole width', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/schemes')
  const groups = page.locator('main section', { has: page.getByRole('heading', { level: 2 }) })
  await expect(groups.first()).toBeVisible()
  for (const group of await groups.all()) {
    expect((await group.boundingBox())?.width).toBeGreaterThan(350)
  }
})
