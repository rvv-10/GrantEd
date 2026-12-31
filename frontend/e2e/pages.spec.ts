import { expect, test } from '@playwright/test'
import { answer, expectItFits, FRESHER, start, title, withoutMotion } from './steps.ts'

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
    await expectItFits(page)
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

test('on a small phone, the logo and the menu share one line', async ({ page }) => {
  await withoutMotion(page)
  await start(page)
  await answer(page, FRESHER)
  await page.getByRole('button', { name: 'See results so far' }).click()
  await expect(page).toHaveTitle('Your results so far | GrantEd') // the menu is at its longest now
  const logo = page.getByRole('banner').getByRole('link', { name: 'GrantEd' })
  const menu = page.getByRole('banner').getByRole('navigation')
  const expectOneLine = async () => {
    for (const width of [320, 360, 375, 390, 416, 417, 768]) {
      await page.setViewportSize({ width, height: 740 })
      const [left, right] = [(await logo.boundingBox())!, (await menu.boundingBox())!]
      expect(left.x + left.width, `${width} wide`).toBeLessThan(right.x)
      expect(right.y, `${width} wide`).toBeLessThan(left.y + left.height)
    }
  }
  await expectOneLine()
  await logo.click()
  await expect(title(page)).toHaveText(/^See what support/)
  await expectOneLine()
})

test('the icons for tabs and home screens are really there', async ({ page }) => {
  await page.goto('/')
  const icons = page.locator('link[rel="icon"], link[rel="apple-touch-icon"]')
  await expect(icons).toHaveCount(2)
  for (const icon of await icons.all()) {
    // A missing file is answered with the home page, so "200" alone would prove nothing.
    const reply = await page.request.get((await icon.getAttribute('href'))!)
    expect(reply.headers()['content-type']).toMatch(/^image\//)
  }
})
