/** What a student does, shared by the tests. */
import { AxeBuilder } from '@axe-core/playwright'
import { expect, type Page } from '@playwright/test'

/** Someone in the first year of their first degree at UCD, from Dublin, with a low income. */
export const FRESHER: [question: RegExp, answer: string][] = [
  [/^Which college/, 'University College Dublin (UCD)'],
  [/^What level is your course\?/, 'Undergraduate'],
  [/full-time or part-time/, 'Full-time'],
  [/^Where do you normally live/, 'Republic of Ireland'],
  [/citizenship/, 'Irish'],
  [/^In the 5 years before/, 'The Republic of Ireland'],
  [/^What do you study/, 'Science or maths'],
  [/lead to\?/, 'A degree, such as a BA or BSc'],
  [/NFQ/, '8'],
  [/^How many years/, '4'],
  [/first year of your course/, 'Yes'],
  [/^Are you repeating/, 'No'],
  [/SUSI's approved list/, 'Yes'],
  [/tuition fees are you charged/, 'None: the State pays my tuition fees'],
  [/Revenue's approved list/, 'Yes'],
  [/highest college or university qualification/, 'None'],
  [/higher qualification than any/, 'Yes'],
  [/first time in higher education/, 'Yes'],
  [/^How old/, '18'],
  [/identify as female/, 'No'],
  [/disability/, 'No'],
  [/dependent children/, '1'],
  [/other people in your household/, '0'],
  [/total income/, 'Less than'],
  [/social welfare payment/, 'No'],
  [/Back to Education/, 'No'],
  [/UK funding body/, 'No'],
  [/^Who pays your rent/, 'Nobody'],
  [/pay any Income Tax in Ireland for/, 'No'],
  [/^Does the parent who pays/, 'Yes'],
  [/^How much did your parent pay/, 'Less than'],
]

/** Each page's main heading, which on the assessment is the question. */
export const title = (page: Page) => page.getByRole('heading', { level: 1 })

/** Leaves the question on the page. True once every question is done. */
export async function isFinished(page: Page): Promise<boolean> {
  return (await title(page).textContent()) === 'Check your answers'
}

/**
 * Waits for the next question. It takes a quarter of a second at least: tests run two at a time
 * from one address, which may send 50 requests in 5 seconds (infrastructure/caddy/Caddyfile).
 * Faster than that, and the site rightly refuses.
 */
export async function nextAfter(page: Page, words: string) {
  await Promise.all([expect(title(page)).not.toHaveText(words), page.waitForTimeout(250)])
}

/** Answers the question on the page and waits for the next one. */
export async function answer(page: Page, answers: typeof FRESHER) {
  const words = (await title(page).textContent()) ?? ''
  const found = answers.find(([asked]) => asked.test(words))
  if (!found) throw new Error(`No answer is ready for: ${words}`)
  const agree = page.getByRole('checkbox', { name: /I agree/ }) // beside the question on health
  if (await agree.count()) await agree.check()
  const box = page.getByRole('textbox')
  if (await box.count()) {
    await box.fill(found[1])
    await page.getByRole('button', { name: 'Continue' }).click()
  } else {
    await page.getByRole('main').getByRole('button', { name: found[1] }).first().click()
  }
  await nextAfter(page, words)
}

export async function start(page: Page) {
  await page.goto('/')
  await expect(title(page)).toHaveAccessibleName(
    /^See what support fits you ?, and what to do next\.$/,
  )
  await page.getByRole('main').getByRole('link', { name: 'Find my support' }).first().click()
  await expect(title(page)).toHaveText('Before you start')
  await page.getByRole('button', { name: 'I understand, start' }).click()
  await expect(title(page)).toHaveText(/^Which college/)
}

/** Skips the half second in which one page fades into the next, for tests with 40 questions. */
export const withoutMotion = (page: Page) => page.emulateMedia({ reducedMotion: 'reduce' })

/** Everything that's folded, at once, so it can be read and checked. */
export async function openAll(page: Page) {
  await page
    .locator('main details')
    .evaluateAll((folds: HTMLDetailsElement[]) => folds.forEach((fold) => (fold.open = true)))
}

/** axe finds what a rule can find. It isn't proof on its own (frontend/README.md). */
export async function expectNoKnownProblems(page: Page) {
  const { violations } = await new AxeBuilder({ page }).analyze()
  expect(violations.map(({ id, nodes }) => [id, nodes.map(({ target }) => target)])).toEqual([])
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)
  expect(overflow, 'wider than the screen').toBeLessThanOrEqual(0)
}

/** On a small phone, a big screen and everything between, and then with text at 200%. */
export async function expectItFits(page: Page) {
  for (const width of [320, 390, 768, 1024, 1440]) {
    await page.setViewportSize({ width, height: 900 })
    await expectNoKnownProblems(page)
  }
  await page.setViewportSize({ width: 390, height: 844 })
  await page.evaluate(() => (document.documentElement.style.fontSize = '32px'))
  await expectNoKnownProblems(page)
}
