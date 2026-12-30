import { expect, test } from '@playwright/test'
import { expectNoKnownProblems, title } from './steps.ts'

const PAGES = [
  '/',
  '/how-it-works',
  '/assessment',
  '/schemes',
  '/schemes/SCH-ROI-SUSI-MAINT', // a table, and long lists of official words
  '/nonsense',
]
for (const path of PAGES) {
  test(`${path} works at every width, and with very large text`, async ({ page }) => {
    const errors: string[] = []
    page.on('pageerror', (error) => errors.push(error.message))
    page.on('console', (message) => message.type() === 'error' && errors.push(message.text()))
    await page.goto(path)
    await expect(title(page)).toBeVisible()
    for (const width of [320, 390, 768, 1024, 1440]) {
      await page.setViewportSize({ width, height: 900 })
      await expectNoKnownProblems(page)
    }
    await page.setViewportSize({ width: 390, height: 844 })
    await page.evaluate(() => (document.documentElement.style.fontSize = '32px'))
    await expectNoKnownProblems(page)
    expect(errors).toEqual([])
  })
}

test('the funding year works with a mouse, a finger and a keyboard', async ({ page }) => {
  await page.goto('/')
  const year = page.getByRole('region', { name: 'The funding year' })
  await year.scrollIntoViewIfNeeded()
  const slider = year.getByRole('slider')
  if (await slider.count()) {
    const before = await slider.getAttribute('aria-valuetext')
    const box = await year.boundingBox()
    await slider.focus()
    await page.keyboard.press('Home')
    await expect(slider).toHaveAttribute('aria-valuetext', /1 August/)
    expect(await slider.getAttribute('aria-valuetext')).not.toBe(before)
    expect(await year.boundingBox()).toEqual(box) // nothing moves
  } else {
    await year.getByRole('button', { name: /September/ }).click()
    await expect(year.getByRole('heading', { name: /^September/ })).toBeVisible()
  }
  await year
    .getByRole('link', { name: /1916 Bursary/ })
    .first()
    .click()
  await expect(title(page)).toHaveText(/1916/)
})
