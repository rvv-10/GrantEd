/** The questionnaire, against a small stand-in for the API with five questions. */
import { screen, waitFor, within } from '@testing-library/react'
import { beforeEach, expect, test } from 'vitest'
import type { Answers, NextQuestions, Question } from '../../services/api'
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

const sent = (): Answers[] => network.mock.calls.map(([, init]) => JSON.parse(String(init?.body)))
const click = (name: string | RegExp) => screen.getByRole('button', { name })

beforeEach(() => {
  network.mockImplementation(async (_, init) =>
    Response.json(nextQuestions(JSON.parse(String(init?.body)))),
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
