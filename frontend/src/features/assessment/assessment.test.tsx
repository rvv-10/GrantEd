/** The questionnaire, against a small stand-in for the API with five questions. */
import { screen, waitFor, within } from '@testing-library/react'
import { beforeEach, expect, test } from 'vitest'
import type { Answers, Assessment, NextQuestions, Question, Result } from '../../services/api'
import { heading, network, open } from '../../testing'

const plain = { hint: '', choices: [], lowest: null, highest: null, sensitive: false }
const yesOrNo = [
  { value: true, label: 'Yes' },
  { value: false, label: 'No' },
]
const RENTS: Question = {
  ...plain,
  name: 'rent_payer',
  topic: 'Your rent',
  question: 'Who pays your rent?',
  choices: [
    { value: 'student', label: 'I do' },
    { value: 'nobody', label: 'Nobody. I don’t rent' },
  ],
}
const LANDLORD: Question = {
  ...plain,
  name: 'landlord_is_housing_body',
  topic: 'Your rent',
  question: 'Is your landlord a council?',
  choices: yesOrNo,
}
const CHILDREN: Question = {
  ...plain,
  name: 'dependent_children',
  topic: 'Your household',
  question: 'How many children?',
  hint: 'Count everyone under 16',
  lowest: 0,
  highest: 20,
}
const INCOME: Question = {
  ...plain,
  name: 'household_income_eur',
  topic: 'Your household',
  question: 'What was your household income?',
  choices: [
    { value: { low: 0, high: 100 }, label: 'Less than €100' },
    { value: { low: 100, high: null }, label: '€100 or more' },
  ],
  sensitive: true,
}

/** Like the real API: the landlord question is only for people who rent. */
function nextQuestions(answers: Answers): NextQuestions {
  const rents = answers.rent_payer !== 'nobody'
  const wanted = [RENTS, ...(rents ? [LANDLORD] : []), CHILDREN, INCOME]
  return {
    questions: wanted.filter(({ name }) => !(name in answers)),
    unneeded: !rents && 'landlord_is_housing_body' in answers ? ['landlord_is_housing_body'] : [],
  }
}

const RESULT: Result = {
  scheme_id: 'SCH-A',
  name: 'Fund A',
  year: '2026-27',
  claimant: 'student',
  group: 'likely_eligible',
  discretionary: false,
  needs_exception: false,
  questions: [],
  checks: [],
  reasons: [],
  official_url: 'https://example.org/a',
  application_url: 'https://example.org/a/apply',
  verified_on: '2026-12-25',
  published: true,
}
const CREDIT: Result = { ...RESULT, scheme_id: 'SCH-B', name: 'Credit B', year: '2026' }
const RESULTS: Assessment = {
  notice: 'This is guidance, not an official decision.',
  as_of: '2026-12-25',
  results: [
    RESULT,
    { ...CREDIT, claimant: 'parent', group: 'potentially_eligible', needs_exception: true },
    {
      ...RESULT,
      scheme_id: 'SCH-C',
      name: 'Loan C',
      group: 'more_information_needed',
      questions: ['a'],
    },
    { ...CREDIT, group: 'not_matched' }, // the student's own claim. The parent's is listed
    { ...RESULT, scheme_id: 'SCH-D', name: 'Bursary D', group: 'not_matched' },
  ],
}

const sent = (): Answers[] => network.mock.calls.map(([, init]) => JSON.parse(String(init?.body)))
const click = (name: string | RegExp) => screen.getByRole('button', { name })

beforeEach(() => {
  network.mockImplementation(async (url, init) =>
    Response.json(
      String(url).endsWith('/evaluate') ? RESULTS : nextQuestions(JSON.parse(String(init?.body))),
    ),
  )
})

/** Answer everything, and arrive at the page for checking the answers. */
async function finish() {
  const { user, router } = open('/assessment')
  await heading('Who pays your rent?')
  await user.click(screen.getByLabelText('I do'))
  await user.click(click('Continue'))
  await heading('Is your landlord a council?')
  await user.click(screen.getByLabelText('No'))
  await user.click(click('Continue'))
  await heading('How many children?')
  await user.type(screen.getByRole('textbox'), '2')
  await user.click(click('Continue'))
  await heading('What was your household income?')
  await user.click(screen.getByLabelText('€100 or more'))
  await user.click(click('Continue'))
  await heading('Check your answers')
  return { user, router }
}

test('the home page leads to the first question, and nothing is sent with it', async () => {
  const { user } = open('/')
  await user.click(await screen.findByRole('link', { name: 'Start your assessment' }))
  await waitFor(async () =>
    expect(document.activeElement).toBe(await heading('Who pays your rent?')),
  )
  expect(network.mock.calls[0][0]).toBe('/api/v1/eligibility/questions')
  expect(sent()).toEqual([{}])
  expect(document.title).toBe('Question 1: Your rent | GrantEd')
})

test('answers of every kind are sent as the API gave them, and shown at the end', async () => {
  const { router } = await finish()
  expect(sent().at(-1)).toEqual({
    rent_payer: 'student',
    landlord_is_housing_body: false,
    dependent_children: 2,
    household_income_eur: { low: 100, high: null },
  })
  const answers = screen.getAllByRole('definition').map((item) => item.textContent)
  expect(answers).toEqual(['I do', 'No', '2', '€100 or more'].flatMap((words) => [words, 'Change']))
  // The answers are in memory only: not in the address, the history or the browser's storage.
  expect(router.state.location).toMatchObject({ pathname: '/assessment', search: '', hash: '' })
  expect(router.state.location.state).toEqual({ position: 4, focusHeading: true })
  expect(localStorage).toHaveLength(0)
  expect(sessionStorage).toHaveLength(0)
})

test('a question that no longer applies is never asked', async () => {
  const { user } = open('/assessment')
  await heading('Who pays your rent?')
  screen.getByText('Question 1, with up to 3 more')
  await user.click(screen.getByLabelText(/i don’t rent/i))
  await user.click(click('Continue'))
  const next = await heading('How many children?')
  screen.getByText('Question 2, with up to 1 more')
  await waitFor(() => expect(document.activeElement).toBe(next))
})

test('skipping sends nothing for that question and moves on', async () => {
  const { user } = open('/assessment')
  await heading('Who pays your rent?')
  expect(screen.queryByRole('button', { name: 'Prefer not to say' })).toBeNull()
  await user.click(click('Not sure'))
  await heading('Is your landlord a council?')
  await user.click(click('Not sure'))
  await heading('How many children?')
  await user.click(click('Not sure'))
  await heading('What was your household income?')
  await user.click(click('Prefer not to say'))
  await heading('Check your answers')
  expect(sent()).toEqual([{}, {}, {}, {}, {}])
  expect(screen.getAllByText('Not sure')).toHaveLength(3)
  screen.getByText('Prefer not to say')
})

test('continuing without an answer explains what to do, and sends nothing', async () => {
  const { user } = open('/assessment')
  await heading('Who pays your rent?')
  await user.click(click('Continue'))
  const group = screen.getByRole('group', { name: 'Who pays your rent?' })
  expect(document.getElementById(group.getAttribute('aria-describedby')!)?.textContent).toMatch(
    /choose an answer/i,
  )
  expect(document.activeElement).toBe(within(group).getAllByRole('radio')[0])
  expect(network).toHaveBeenCalledTimes(1)
})

test.each([
  ['', /enter a number, or/i],
  ['two', /whole number in digits/i],
  ['1.5', /whole number in digits/i],
  ['-1', /whole number in digits/i],
  ['21', /from 0 to 20/i],
])('the number “%s” is refused with a reason', async (typed, reason) => {
  const { user } = open('/assessment')
  await heading('Who pays your rent?')
  await user.click(screen.getByLabelText(/i don’t rent/i))
  await user.click(click('Continue'))
  const box = await screen.findByRole('textbox', { name: 'How many children?' })
  await user.type(box, `${typed}{Enter}`)
  screen.getByText(reason)
  expect(box.getAttribute('aria-invalid')).toBe('true')
  expect(box.getAttribute('aria-describedby')).toBe('hint mistake')
  expect(document.activeElement).toBe(box)
})

test('going back shows the old answer, with the button and with the browser', async () => {
  const { user, router } = open('/assessment')
  await heading('Who pays your rent?')
  await user.click(screen.getByLabelText('I do'))
  await user.click(click('Continue'))
  await heading('Is your landlord a council?')
  await router.navigate(-1)
  await heading('Who pays your rent?')
  expect(screen.getByLabelText<HTMLInputElement>('I do').checked).toBe(true)

  await user.click(click('Continue'))
  await heading('Is your landlord a council?')
  await user.click(click('Previous question'))
  await heading('Who pays your rent?')
  expect(screen.queryByRole('button', { name: 'Previous question' })).toBeNull()
})

test('changing an answer drops the ones it makes pointless and keeps the rest', async () => {
  const { user } = await finish()
  await user.click(click('Change: Who pays your rent?'))
  await heading('Who pays your rent?')
  await user.click(screen.getByLabelText(/i don’t rent/i))
  await user.click(click('Continue'))
  await heading('Check your answers') // the other answers still stand
  expect(screen.queryByText('Is your landlord a council?')).toBeNull()
  screen.getByText('€100 or more')
})

test('the answers survive a look at another page, and can be cleared', async () => {
  const { user } = await finish()
  await user.click(screen.getByRole('link', { name: 'GrantEd' }))
  await user.click(await screen.findByRole('link', { name: 'Start your assessment' }))
  await heading('Check your answers')
  await user.click(click('Clear my answers and start again'))
  await heading('Who pays your rent?')
  expect(screen.getByLabelText<HTMLInputElement>('I do').checked).toBe(false)
})

test('a failed request keeps the answer, and Continue tries again', async () => {
  const { user } = open('/assessment')
  await heading('Who pays your rent?')
  await user.click(screen.getByLabelText('I do'))
  network.mockRejectedValueOnce(new TypeError('Failed to fetch'))
  await user.click(click('Continue'))
  await screen.findByText(/can't reach grantEd.*still here/i)
  await user.click(click('Continue'))
  await heading('Is your landlord a council?')
})

test('a late reply can’t move someone who has gone back', async () => {
  const { user, router } = open('/assessment')
  await heading('Who pays your rent?')
  await user.click(click('Not sure'))
  await heading('Is your landlord a council?')
  let signal: AbortSignal | null | undefined
  network.mockImplementationOnce((_, init) => {
    signal = init?.signal
    return new Promise((_resolve, reject) =>
      signal?.addEventListener('abort', () => reject(signal?.reason)),
    )
  })
  await user.click(click('Not sure'))
  await user.click(click('Not sure')) // a second click sends nothing more
  expect(network).toHaveBeenCalledTimes(3)
  await router.navigate(-1)
  await heading('Who pays your rent?')
  expect(signal?.aborted).toBe(true)
  expect(screen.getByRole('alert').textContent).toBe('')
})

test('with nothing published, it says so', async () => {
  network.mockImplementation(async () => Response.json({ questions: [], unneeded: [] }))
  open('/assessment')
  await heading(/nothing to ask yet/i)
})

// --- Results -------------------------------------------------------------------------------------

test('the finished answers are sent once, and the results are grouped', async () => {
  const { user, router } = await finish()
  const answers = sent().at(-1)
  await user.click(click('See my results'))
  const title = await heading('Your results')
  await waitFor(() => expect(document.activeElement).toBe(title))
  expect(network.mock.calls.at(-1)?.[0]).toBe('/api/v1/eligibility/evaluate')
  expect(sent().at(-1)).toEqual(answers)

  screen.getByText(RESULTS.notice)
  const groups = screen.getAllByRole('heading', { level: 2 }).map((item) => item.textContent)
  expect(groups).toEqual([
    'Likely eligible (1)',
    'Potentially eligible (1)',
    'More information needed (1)',
  ])
  const credit = within(screen.getByRole('region', { name: /potentially/i }))
  credit.getByText('2026, claimed by your parent')
  credit.getByText(/only possible if .* exceptions applies/i)
  screen.getByText(/1 question you haven’t answered/i)
  screen.getByText(/1 other scheme doesn’t match/i)
  expect(screen.queryByText('Bursary D')).toBeNull()
  const link = screen.getByRole('link', { name: 'Official page for Fund A' })
  expect(link.getAttribute('href')).toBe('https://example.org/a')

  // Still nothing outside this tab's memory.
  expect(router.state.location).toMatchObject({ pathname: '/results', search: '', state: null })
  expect(localStorage).toHaveLength(0)
  expect(sessionStorage).toHaveLength(0)
})

test('results can be seen early, and the questions carry on from there', async () => {
  const { user } = open('/assessment')
  await heading('Who pays your rent?')
  expect(screen.queryByRole('button', { name: 'See results so far' })).toBeNull()
  await user.click(screen.getByLabelText('I do'))
  await user.click(click('Continue'))
  await heading('Is your landlord a council?')

  await user.click(click('See results so far'))
  await heading('Your results so far')
  expect(sent().at(-1)).toEqual({ rent_payer: 'student' })
  screen.getByText(/up to 3 questions left/i)
  await user.click(screen.getByRole('link', { name: 'Answer more questions' }))
  await heading('Is your landlord a council?')
})

test('a new answer clears the old results', async () => {
  const { user, router } = await finish()
  await user.click(click('See my results'))
  await heading('Your results')
  await user.click(screen.getByRole('link', { name: 'Check or change your answers' }))
  await heading('Check your answers')
  await router.navigate(-1)
  await heading('Your results') // nothing has changed yet
  await user.click(screen.getByRole('link', { name: 'Check or change your answers' }))
  await user.click(await screen.findByRole('button', { name: 'Change: How many children?' }))
  await user.clear(await screen.findByRole('textbox'))
  await user.type(screen.getByRole('textbox'), '1{Enter}')
  await heading('Check your answers')
  await router.navigate('/results')
  await heading('No results to show yet')
  await user.click(screen.getByRole('link', { name: 'Go back to your answers' }))
  await heading('Check your answers')
})

test('the results address on its own leads to the questions', async () => {
  open('/results')
  await heading('No results to show yet')
  screen.getByRole('link', { name: 'Start your assessment' })
  expect(network).not.toHaveBeenCalled()
})

test('when nothing matches, it says so', async () => {
  const { user } = await finish()
  const none = RESULTS.results.map((result): Result => ({ ...result, group: 'not_matched' }))
  network.mockResolvedValueOnce(Response.json({ ...RESULTS, results: none }))
  await user.click(click('See my results'))
  await screen.findByText(/none of the schemes GrantEd checks match/i)
  expect(screen.queryByRole('heading', { level: 2 })).toBeNull()
})

test('if the results can’t be fetched, the answers stay and trying again works', async () => {
  const { user } = await finish()
  network.mockResolvedValueOnce(new Response('{}', { status: 503 }))
  await user.click(click('See my results'))
  await screen.findByText(/isn't available right now.*still here/i)
  screen.getByText('€100 or more')
  await user.click(click('See my results'))
  await heading('Your results')
})

test('a reply that arrives after they leave doesn’t pull them back', async () => {
  const { user } = await finish()
  const answers: ((response: Response) => void)[] = []
  network.mockImplementation(() => new Promise((resolve) => answers.push(resolve)))
  await user.click(click('See my results'))
  await screen.findByText('Checking…')
  await user.click(screen.getByRole('link', { name: 'Schemes' }))
  await waitFor(() => expect(answers).toHaveLength(2))
  expect(network.mock.calls.at(-2)?.[1]?.signal?.aborted).toBe(true)
  answers[1](Response.json([]))
  await heading('Schemes')
})
