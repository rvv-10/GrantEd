import { expect, test, type Page } from '@playwright/test'
import {
  answer,
  expectItFits,
  expectNoKnownProblems,
  FRESHER,
  isFinished,
  openAll,
  start,
  title,
  withoutMotion,
} from './steps.ts'

const ucd = (page: Page) => page.getByRole('button', { name: /UCD/ })

test('a student answers every question and gets explained results', async ({ page }) => {
  const addresses: string[] = []
  page.on('framenavigated', (frame) => addresses.push(frame.url()))
  await start(page)
  await expectNoKnownProblems(page)
  while (!(await isFinished(page))) await answer(page, FRESHER)
  await expectNoKnownProblems(page)

  await page.getByRole('button', { name: 'See my results' }).click()
  await expect(page).toHaveTitle('Your results | GrantEd')
  await expect(title(page)).toBeFocused()
  await expect(page.getByRole('link', { name: /Queen's Bursary/ })).toHaveCount(0)
  // Everything on the page, folded or not, is checked and fits the screen.
  await openAll(page)
  await expectNoKnownProblems(page)

  const closed = page.locator('section', {
    has: page.getByRole('heading', { name: 'Closed this year' }), // since 5 November 2026
  })
  await closed.getByRole('link', { name: 'SUSI maintenance grant (undergraduate)' }).click()
  await expect(title(page)).toHaveText('SUSI maintenance grant (undergraduate)')
  await expect(page.getByText(/^\d+ matched$/)).toBeVisible()
  await page.getByText('You study full-time.').click()
  await expect(page.getByRole('main').getByRole('link', { name: /SUSI/ }).first()).toHaveAttribute(
    'href',
    /^https:\/\/www\.susi\.ie\//,
  )
  await expectNoKnownProblems(page)

  // ADR 0001: no answer is kept anywhere but the tab's memory.
  for (const address of addresses) expect(address).toMatch(/^[^?#]+$/)
  const kept = await page.evaluate(() => [localStorage.length, document.cookie])
  expect(kept).toEqual([0, ''])
  expect(await page.evaluate(() => JSON.stringify(history.state))).not.toMatch(/ucd|irish|income/i)
  await page.getByRole('link', { name: 'My results' }).first().click()
  await expect(page).toHaveTitle('Your results | GrantEd')
  await page.reload()
  await expect(title(page)).toHaveText('No results to show yet')
})

test('a student who skips everything is told what’s missing, never yes or no', async ({ page }) => {
  await withoutMotion(page)
  await start(page)
  while (!(await isFinished(page))) {
    const before = (await title(page).textContent()) ?? ''
    await page.getByRole('button', { name: 'Not sure' }).click()
    await expect(title(page)).not.toHaveText(before)
  }
  await page.getByRole('button', { name: 'See my results' }).click()
  await expect(title(page)).toHaveText(/could fit so far$/)
  await expect(page.getByText(/looks like a fit|didn’t match/i)).toHaveCount(0)
  await expect(page.getByText(/^0 of \d+ matched$/).first()).toBeVisible()
  await page.getByRole('main').getByRole('link', { name: 'Rent Tax Credit' }).last().click()
  const question = page.getByRole('link', { name: /pays your rent/ }).first()
  await question.click()
  await expect(title(page)).toHaveText(/pays your rent/)
})

test('changing an answer takes back what no longer applies', async ({ page }) => {
  await withoutMotion(page)
  await start(page)
  while (!(await isFinished(page))) await answer(page, FRESHER)
  await page.getByRole('button', { name: /^Change: Which college/ }).click()
  await page.getByRole('button', { name: "Queen's University Belfast" }).click()
  await expect(title(page)).not.toHaveText(/^Which college/)
  await page.getByRole('button', { name: 'See results so far' }).click()
  await expect(page).toHaveTitle('Your results so far | GrantEd')
  await openAll(page) // it's under “didn't match”, with the reason
  await expect(page.getByRole('link', { name: /Queen's Bursary/ })).not.toHaveCount(0)
  await expect(page.getByRole('link', { name: /^UCD/ })).toHaveCount(0)
  await expectItFits(page)
})

test('the Back button and the skip link keep a student’s place', async ({ page }) => {
  await start(page)
  await answer(page, FRESHER)
  await answer(page, FRESHER)
  await page.goBack()
  await page.goBack()
  await expect(title(page)).toHaveText(/^Which college/)
  await expect(title(page)).toBeFocused()
  await expect(ucd(page)).toHaveAttribute('aria-pressed', 'true')

  await page.getByRole('link', { name: 'Skip to main content' }).focus()
  await page.keyboard.press('Enter')
  await expect(page.getByRole('main')).toBeFocused()
  await expect(title(page)).toHaveText(/^Which college/)
})

test('a failed request loses nothing', async ({ page }) => {
  await start(page)
  await page.route('**/api/v1/eligibility/questions', (route) => route.abort())
  await ucd(page).click()
  await expect(page.getByRole('alert')).toContainText("We can't reach GrantEd")
  await page.unroute('**/api/v1/eligibility/questions')
  await expect(ucd(page)).toHaveAttribute('aria-pressed', 'true')
  await ucd(page).click()
  await expect(title(page)).toHaveText('What level is your course?')
})

test('the count of schemes still possible is always in view, and goes down', async ({ page }) => {
  await start(page)
  const aside = page.getByRole('complementary', { name: 'Schemes still possible' })
  const count = async () => Number(/\d+/.exec(await aside.innerText())?.[0])
  const before = await count()
  while (!(await isFinished(page))) {
    await answer(page, FRESHER)
    await expect(aside).toBeInViewport()
  }
  expect(await count()).toBeLessThan(before)

  // On a phone it's a drawer. A keyboard's place must never be hidden behind it.
  const handle = aside.getByRole('button')
  if (!(await handle.isVisible())) return
  await expect(aside.getByText('Grants')).toBeHidden()
  await handle.click()
  await expect(aside.getByText('Grants')).toBeVisible()
  await aside.getByRole('list').focus() // it scrolls on a short screen, so a keyboard needs it
  await expect(aside.getByRole('list')).toBeFocused()
  await expectNoKnownProblems(page)
  await handle.click()
  await expect(aside.getByText('Grants')).toBeHidden() // it has finished closing
  await title(page).focus()
  const drawer = (await aside.boundingBox())!
  for (let press = 0; press < 12; press++) {
    await page.keyboard.press('Tab')
    const box = (await page.locator(':focus').boundingBox())!
    expect(box.y + box.height).toBeLessThanOrEqual(drawer.y)
  }
})
