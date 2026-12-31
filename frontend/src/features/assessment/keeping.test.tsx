/** The privacy step, the health question, and what this browser keeps (ADR 0012). */
import { cleanup, screen, waitFor } from '@testing-library/react'
import { beforeEach, expect, test, vi } from 'vitest'
import type { Answers, Assessment, NextQuestions, Question } from '../../services/api'
import { heading, network, open, seeNotice } from '../../testing'
import { readKept } from './keeping'

const question = (name: string, words: string, more: Partial<Question> = {}): Question => ({
  name,
  topic: 'About you',
  question: words,
  hint: '',
  choices: [
    { value: true, label: 'Yes' },
    { value: false, label: 'No' },
  ],
  lowest: null,
  highest: null,
  sensitive: false,
  needs_consent: false,
  ...more,
})
const FIRST = question('is_first_year', 'Are you in first year?')
const HEALTH = question('has_disability_affecting_study', 'Do you have a disability?', {
  sensitive: true,
  needs_consent: true,
})
const LAST = question('is_repeating_year', 'Are you repeating?')

const next = (answers: Answers): NextQuestions => ({
  questions: [FIRST, HEALTH, LAST].filter(({ name }) => !(name in answers)),
  unneeded: [],
  still_possible: [{ category: 'bursary', possible: 1, total: 1 }],
})
const RESULTS: Assessment = {
  notice: 'This is guidance.',
  as_of: '2026-12-31',
  money_page: null,
  elsewhere: 0,
  results: [],
}

const sent = (): Answers[] =>
  network.mock.calls.flatMap(([, init]) => (init?.body ? [JSON.parse(String(init.body))] : []))
const click = (name: string | RegExp) => screen.getByRole('button', { name })
const inBrowser = () => JSON.stringify([{ ...localStorage }, { ...sessionStorage }])
/** A new page with the same storage, which is what a reload is. */
function reload(address = '/assessment') {
  cleanup()
  return open(address)
}

beforeEach(() => {
  vi.useRealTimers()
  network.mockImplementation(async (url, init) =>
    Response.json(
      !init?.body
        ? []
        : String(url).endsWith('/evaluate')
          ? RESULTS
          : next(JSON.parse(String(init.body))),
    ),
  )
})

// --- The privacy step ----------------------------------------------------------------------------

test('the questions start only once the student has seen what happens to their answers', async () => {
  const { user, router } = open('/assessment')
  await heading('Before you start')
  expect(screen.queryByText('Are you in first year?')).toBeNull()
  expect(inBrowser()).toBe('[{},{}]') // nothing is saved before they press the button
  const notice = screen.getByRole('link', { name: 'full privacy notice' })
  expect(notice.getAttribute('href')).toBe('/privacy')
  screen.getByText(/not an official decision/)

  await user.click(click('I understand, start'))
  await waitFor(async () =>
    expect(document.activeElement).toBe(await heading('Are you in first year?')),
  )
  await router.navigate('/')
  await router.navigate('/assessment')
  await heading('Are you in first year?') // once is enough
})

test('a new version of the notice is shown before going on, and loses no answers', async () => {
  const { user } = open('/assessment')
  await user.click(await screen.findByRole('button', { name: 'I understand, start' }))
  await heading('Are you in first year?')
  await user.click(click('Yes'))
  await heading('Do you have a disability?')
  sessionStorage.setItem(
    'granted.answers',
    sessionStorage
      .getItem('granted.answers')!
      .replace(/"notice":"[\d-]+"/, '"notice":"2020-01-01"'),
  )
  const again = reload()
  await heading('Before you start')
  await again.user.click(click('I understand, carry on'))
  await heading('Do you have a disability?')
})

// --- The health question -------------------------------------------------------------------------

/** At the question about disability, with the one before it answered. */
async function atHealth() {
  seeNotice()
  const opened = open('/assessment')
  await heading('Are you in first year?')
  await opened.user.click(click('Yes'))
  await heading('Do you have a disability?')
  return opened
}

test('an answer about health is sent only once the student has agreed', async () => {
  const { user } = await atHealth()
  const before = sent().length
  await user.click(click('Yes'))
  screen.getByText(/tick the box to answer this one/i)
  expect(sent()).toHaveLength(before)
  const box = screen.getByRole('checkbox', { name: /I agree/ })
  expect(document.activeElement).toBe(box)
  expect((box as HTMLInputElement).checked).toBe(false)

  await user.click(box)
  await user.click(click('Yes'))
  await heading('Are you repeating?')
  expect(sent().at(-1)).toEqual({
    is_first_year: true,
    has_disability_affecting_study: true,
    agrees_to_health_use: true,
  })
})

test('skipping it needs no consent, and taking consent back removes the answer', async () => {
  const { user } = await atHealth()
  await user.click(click('Prefer not to say'))
  await heading('Are you repeating?')
  expect(sent().at(-1)).toEqual({ is_first_year: true })

  await user.click(click('Previous question'))
  await heading('Do you have a disability?')
  await user.click(screen.getByRole('checkbox'))
  await user.click(click('No'))
  await heading('Are you repeating?')
  expect(sent().at(-1)).toHaveProperty('agrees_to_health_use', true)
  await user.click(click('Previous question'))
  await heading('Do you have a disability?')
  await user.click(click('Prefer not to say'))
  await heading('Are you repeating?')
  expect(sent().at(-1)).toEqual({ is_first_year: true })
})

test('an answer about health is never written to the browser, even when the rest is', async () => {
  const { user } = await atHealth()
  await user.click(screen.getByRole('checkbox'))
  await user.click(click('Yes'))
  await heading('Are you repeating?')
  await user.click(click('Save for later'))
  await user.click(click('Save my answers here'))
  expect(inBrowser()).toContain('is_first_year')
  expect(inBrowser()).not.toMatch(/disability|health/)
  reload()
  await heading('Do you have a disability?') // so it's asked again
  expect((screen.getByRole('checkbox') as HTMLInputElement).checked).toBe(false)
})

// --- Keeping answers -----------------------------------------------------------------------------

test('a reload loses nothing: not the answers, and not the results', async () => {
  const { user } = await atHealth()
  await user.click(click('Not sure'))
  await heading('Are you repeating?')
  expect(localStorage).toHaveLength(0) // only this tab, because they haven't asked for more
  reload()
  await heading('Are you repeating?')
  expect(sent().at(-1)).toEqual({ is_first_year: true })

  const results = reload('/results')
  await heading(/no match this time/i)
  expect(network.mock.lastCall?.[0]).toBe('/api/v1/eligibility/evaluate')
  await results.user.click(click('Delete my answers'))
  await heading('No results to show yet')
  expect(inBrowser()).not.toContain('is_first_year')
  reload()
  await heading('Are you in first year?')
})

test('if the results can’t be worked out after a reload, the answers are still there', async () => {
  await atHealth()
  network.mockRejectedValue(new TypeError('Failed to fetch'))
  reload('/results')
  await heading("We can't reach GrantEd")
  screen.getByText(/your answers are still here/i)
  expect(inBrowser()).toContain('is_first_year')
})

test('answers stay on the device only if asked, and for 30 days after the last change', async () => {
  const { user } = await atHealth()
  await user.click(click('Save for later'))
  screen.getByText(/don’t do this on a shared computer/i)
  expect(localStorage).toHaveLength(0) // asking isn't agreeing
  await user.click(click('Save my answers here'))
  expect(localStorage).toHaveLength(1)
  expect(sessionStorage).toHaveLength(0) // one copy
  screen.getByText(/saved in this browser until \d+ \w+ \d{4}/)
  expect(document.activeElement).toBe(click('Stop saving them'))

  sessionStorage.clear() // the tab was closed
  const days = (count: number) => Date.now() + count * 24 * 60 * 60 * 1000
  expect(readKept(days(29)).steps).toHaveLength(1)
  reload()
  await heading('Do you have a disability?')
  expect(readKept(days(31)).steps).toHaveLength(0)
  expect(localStorage).toHaveLength(0) // deleted, and not only ignored
})

test('they can stop keeping them without losing them', async () => {
  const { user } = await atHealth()
  await user.click(click('Save for later'))
  await user.click(click('Save my answers here'))
  await user.click(click('Stop saving them'))
  expect(localStorage).toHaveLength(0)
  screen.getByText(/only in this tab/)
  reload()
  await heading('Do you have a disability?')
})

test('deleting them in one tab stops another tab from putting them back', async () => {
  const { user } = await atHealth()
  await user.click(click('Save for later'))
  await user.click(click('Save my answers here'))
  localStorage.clear() // what the other tab does
  window.dispatchEvent(new StorageEvent('storage', { key: 'granted.answers', newValue: null }))
  await screen.findByRole('button', { name: 'Save for later' })
  await user.click(click('Not sure'))
  await heading('Are you repeating?')
  expect(localStorage).toHaveLength(0)
})

test('a browser that won’t store anything still works, and says so', async () => {
  const { user } = await atHealth()
  const refuses = vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => {
    throw new DOMException('full', 'QuotaExceededError')
  })
  await user.click(click('Save for later'))
  await user.click(click('Save my answers here'))
  screen.getByText(/wouldn’t save them.*still in this tab/i)
  await user.click(click('Not sure'))
  await heading('Are you repeating?')
  refuses.mockRestore()
})

test.each([
  ['cut short', '{"version":1,"steps":[{"quest'],
  ['an older shape', '{"version":0,"steps":[],"notice":null,"until":null}'],
  ['not ours', '{"version":1,"steps":[{"question":{},"answer":{}}]}'],
  ['nothing', 'null'],
])('something in the browser that’s %s is deleted, and does no harm', async (_, text) => {
  sessionStorage.setItem('granted.answers', text)
  localStorage.setItem('granted.answers', text)
  open('/assessment')
  await heading('Before you start')
  expect(inBrowser()).toBe('[{},{}]')
})

test('if a question has changed since, the student is told and asked again', async () => {
  await atHealth()
  network.mockImplementation(async (_, init) => {
    const answers = JSON.parse(String(init?.body))
    return 'is_first_year' in answers
      ? new Response('{}', { status: 422 })
      : Response.json(next(answers))
  })
  reload()
  await heading('Are you in first year?')
  screen.getByText(/questions have changed since your last visit/)
  reload('/results')
  await heading('No results to show yet')
})

// --- The privacy notice --------------------------------------------------------------------------

test('the privacy notice is on every page, and answers can be deleted there', async () => {
  const { user } = await atHealth()
  await user.click(screen.getByRole('link', { name: 'Privacy' }))
  await heading('Privacy notice')
  screen.getByText(/^Your answers stay in this tab until you close it\.$/)
  await user.click(click('Delete my answers'))
  expect(inBrowser()).not.toContain('is_first_year')
  screen.getByRole('link', { name: /^Data Protection Commission/ })
})
