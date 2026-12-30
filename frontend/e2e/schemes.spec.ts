import { expect, test } from '@playwright/test'
import { expectNoKnownProblems, title } from './steps.ts'

test('a student finds a scheme, reads its sources and can go and apply', async ({ page }) => {
  await page.goto('/schemes')
  await expect(title(page)).toHaveText('Schemes') // isVisible() below doesn't wait
  const fold = page.getByRole('button', { name: /^Filters/ })
  if (await fold.isVisible()) await fold.click() // only on a phone
  await page.getByLabel('Your college').selectOption({ label: "Queen's University Belfast" })
  await expect(page.getByRole('link', { name: /^UCD/ })).toHaveCount(0)
  await page.getByLabel('Search').fill('loans')
  await expectNoKnownProblems(page)

  await page.getByRole('link', { name: 'SFNI Tuition Fee Loan', exact: true }).click()
  await expect(title(page)).toHaveText('SFNI Tuition Fee Loan')
  await expect(page.locator('q')).toHaveCount(0)
  await page.getByLabel('Show the official words behind everything').check()
  await expect(page.locator('q').first()).toBeVisible()
  await expectNoKnownProblems(page)
  await expect(page.getByRole('link', { name: /^Where to apply/ })).toHaveAttribute(
    'href',
    /^https:\/\/www\.studentfinanceni\.co\.uk/,
  )

  await page.getByRole('main').getByRole('link', { name: 'All schemes' }).click()
  await expect(page.getByLabel('Search')).toHaveValue('loans') // the filters are still there
})

test('every scheme has a page that works', async ({ page, request }) => {
  const schemes: { id: string; name: string }[] = await (
    await request.get('/api/v1/schemes')
  ).json()
  expect(schemes.length).toBeGreaterThan(10)
  const errors: string[] = []
  page.on('pageerror', (error) => errors.push(error.message))
  page.on('console', (message) => message.type() === 'error' && errors.push(message.text()))
  for (const { id, name } of schemes) {
    await page.goto(`/schemes/${id}`)
    await expect(title(page)).toHaveText(name)
    await expectNoKnownProblems(page)
  }
  expect(errors).toEqual([])
})
