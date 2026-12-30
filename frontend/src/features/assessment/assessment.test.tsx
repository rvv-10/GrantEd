/** The questionnaire, against a small stand-in for the API with five questions. */
import { screen, waitFor, within } from '@testing-library/react'
import { beforeEach, expect, test } from 'vitest'
import type {
  Answers,
  Assessment,
  NextQuestions,
  Question,
  Reason,
  Result,
} from '../../services/api'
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
    still_possible: [
      { category: 'government_grant', possible: rents ? 3 : 1, total: 3 },
      { category: 'bursary', possible: 1, total: 1 },
      { category: 'scholarship', possible: 1, total: 1 },
    ],
  }
}

const REASON: Reason = {
  id: 'r',
  kind: 'condition',
  result: 'TRUE',
  plain_english: 'You study full-time.',
  basis: 'official',
  source: { id: 'SRC-A', title: 'Provider A: who can apply', url: 'https://example.org/who' },
  locator: 'Who can apply',
  quote: 'Full-time students can apply.',
  note: null,
}
const RESULT: Result = {
  scheme_id: 'SCH-A',
  name: 'Fund A',
  year: '2026-27',
  claimant: 'student',
  group: 'likely_eligible',
  discretionary: false,
  needs_exception: false,
  near_limit: false,
  questions: [],
  checks: [],
  met: [],
  unmet: [],
  description: 'Help with everyday costs.',
  provider: 'Provider A',
  category: 'hardship',
  benefit_type: 'grant',
  jurisdiction: 'ROI',
  windows: [],
  closes_rule: null,
  late_applications: null,
  amounts: [],
  amounts_note: 'Your college decides how much.',
  application_method: 'Ask your college.',
  required_documents: null,
  official_url: 'https://example.org/a',
  application_url: 'https://example.org/a/apply',
  verified_on: '2026-12-25',
  published: true,
}
const CREDIT: Result = {
  ...RESULT,
  scheme_id: 'SCH-B',
  name: 'Credit B',
  year: '2026',
  benefit_type: 'tax_credit',
}
const RESULTS: Assessment = {
  notice: 'This is guidance, not an official decision.',
  as_of: '2026-12-25',
  money_page: { college: 'College A', url: 'https://example.org/money' },
  elsewhere: 2,
  results: [
    RESULT,
    {
      ...CREDIT,
      claimant: 'parent',
      group: 'potentially_eligible',
      needs_exception: true,
      unmet: [
        {
          ...REASON,
          plain_english: 'You live in Northern Ireland.',
          result: 'FALSE',
          note: { ...REASON, text: 'Moving there to study doesn’t count.', quote: 'ordinarily' },
        },
      ],
      checks: [{ ...REASON, kind: 'exception', plain_english: 'Refugees can apply too.' }],
    },
    {
      ...RESULT,
      scheme_id: 'SCH-E',
      name: 'Grant E',
      group: 'potentially_eligible',
      met: [REASON],
      checks: [
        {
          ...REASON,
          kind: 'check',
          plain_english: 'The college decides.',
          basis: 'interpretation',
        },
      ],
      windows: [
        {
          applies_to: 'New applicants',
          status: 'closed',
          opens_on: null,
          closes_on: '2026-11-05',
          missing: {},
        },
      ],
      late_applications: 'You can still apply late if your circumstances change.',
    },
    {
      ...RESULT,
      scheme_id: 'SCH-C',
      name: 'Loan C',
      group: 'more_information_needed',
      questions: ['landlord_is_housing_body'],
    },
    { ...CREDIT, group: 'not_matched' }, // the student's own claim. The parent's is listed
    { ...RESULT, scheme_id: 'SCH-D', name: 'Bursary D', group: 'not_matched', unmet: [REASON] },
  ],
}

const sent = (): Answers[] =>
  network.mock.calls.flatMap(([, init]) => (init?.body ? [JSON.parse(String(init.body))] : []))
const part = () => screen.getByText('Part').parentElement?.textContent
const click = (name: string | RegExp) => screen.getByRole('button', { name })

beforeEach(() => {
  network.mockImplementation(async (url, init) =>
    Response.json(
      !init?.body
        ? [] // the home page's list of schemes
        : String(url).endsWith('/evaluate')
          ? RESULTS
          : nextQuestions(JSON.parse(String(init?.body))),
    ),
  )
})

/** Answer everything, and arrive at the page for checking the answers. */
async function finish() {
  const { user, router } = open('/assessment')
  await heading('Who pays your rent?')
  await user.click(click('I do'))
  await heading('Is your landlord a council?')
  await user.click(click('No'))
  await heading('How many children?')
  await user.type(screen.getByRole('textbox'), '2')
  await user.click(click('Continue'))
  await heading('What was your household income?')
  await user.click(click('€100 or more'))
  await heading('Check your answers')
  return { user, router }
}

test('the home page leads to the first question, and nothing is sent with it', async () => {
  const { user } = open('/')
  await user.click((await screen.findAllByRole('link', { name: 'Find my support' }))[0])
  await waitFor(async () =>
    expect(document.activeElement).toBe(await heading('Who pays your rent?')),
  )
  expect(network.mock.lastCall?.[0]).toBe('/api/v1/eligibility/questions')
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
  expect(part()).toBe('Part 1 / 2')
  await user.click(click(/i don’t rent/i))
  const next = await heading('How many children?')
  expect(part()).toBe('Part 2 / 2')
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

test('the count of schemes still possible follows the answers, and opens by kind', async () => {
  const { user } = open('/assessment')
  await heading('Who pays your rent?')
  const aside = screen.getByRole('complementary', { name: 'Schemes still possible' })
  within(aside).getByText('of 5 still possible')
  const kinds = () =>
    within(aside)
      .getAllByRole('listitem')
      .map((item) => item.textContent)
  expect(kinds()).toEqual(['Grants3', 'Scholarships2']) // two categories, one kind
  const handle = within(aside).getByRole('button', { name: /^5 of 5 schemes still possible/ })
  expect(handle.getAttribute('aria-expanded')).toBe('false')
  await user.click(handle)
  expect(handle.getAttribute('aria-expanded')).toBe('true')
  await user.click(click(/i don’t rent/i))
  await heading('How many children?')
  expect(kinds()).toEqual(['Grants1', 'Scholarships2'])
  within(aside).getByRole('button', { name: /^3 of 5/ })
})

test('a part that’s done is a way back to its first question', async () => {
  const { user } = open('/assessment')
  await heading('Who pays your rent?')
  expect(screen.queryByRole('button', { name: /^Go to/ })).toBeNull()
  await user.click(click(/i don’t rent/i))
  await heading('How many children?')
  await user.click(click('Go to Your rent'))
  await heading('Who pays your rent?')
  expect(screen.queryByRole('button', { name: 'Go to Your household' })).toBeNull() // not begun
})

test.each([
  ['', /enter a number, or/i],
  ['two', /digits only/i],
  ['1 2', /digits only/i],
  ['-1', /digits only/i],
  ['1.5', /without a decimal point/i],
  ['21', /from 0 to 20/i],
])('the number “%s” is refused with a reason', async (typed, reason) => {
  const { user } = open('/assessment')
  await heading('Who pays your rent?')
  await user.click(click(/i don’t rent/i))
  const box = await screen.findByRole('textbox', { name: 'How many children?' })
  await user.type(box, `${typed}{Enter}`)
  screen.getByText(reason)
  expect(box.getAttribute('aria-invalid')).toBe('true')
  expect(box.getAttribute('aria-describedby')).toBe('hint mistake')
  expect(document.activeElement).toBe(box)
})

test('a mistake is an alert, and appears again if it’s made again', async () => {
  const { user } = open('/assessment')
  await heading('Who pays your rent?')
  await user.click(click(/i don’t rent/i))
  await heading('How many children?')
  const alert = () => screen.getByText('Check your answer:').closest('[role=alert]')
  await user.click(click('Continue'))
  const first = alert()
  expect(first?.textContent).toMatch(/enter a number/i)
  await user.click(click('Continue'))
  expect(alert()).not.toBeNull()
  expect(alert()).not.toBe(first) // a new element, so a screen reader reads it out again
  expect(network).toHaveBeenCalledTimes(2) // nothing sent since the first answer
})

test('the hint is read out with the question', async () => {
  const { user } = open('/assessment')
  await heading('Who pays your rent?')
  await user.click(click(/i don’t rent/i))
  const question = await heading('How many children?')
  const hint = document.getElementById(question.getAttribute('aria-describedby') ?? '')
  expect(hint?.textContent).toBe('Count everyone under 16.')
})

test('going back to the first question moves focus to it, and skipping to the content stays there', async () => {
  const { user, router } = open('/assessment')
  await heading('Who pays your rent?')
  await user.click(click('I do'))
  await heading('Is your landlord a council?')
  await router.navigate(-1)
  const first = await heading('Who pays your rent?')
  await waitFor(() => expect(document.activeElement).toBe(first))

  const { key } = router.state.location
  await user.click(screen.getByRole('link', { name: 'Skip to main content' }))
  expect(document.activeElement).toBe(screen.getByRole('main'))
  await heading('Who pays your rent?') // not the newest question
  expect(router.state.location.key).toBe(key) // and nothing new in the history
})

test('going back shows the old answer, with the button and with the browser', async () => {
  const { user, router } = open('/assessment')
  await heading('Who pays your rent?')
  await user.click(click('I do'))
  await heading('Is your landlord a council?')
  await router.navigate(-1)
  await heading('Who pays your rent?')
  expect(click('I do').getAttribute('aria-pressed')).toBe('true')
  expect(click('Not sure').getAttribute('aria-pressed')).toBe('false')

  await user.click(click('I do'))
  await heading('Is your landlord a council?')
  await user.click(click('Previous question'))
  await heading('Who pays your rent?')
  expect(screen.queryByRole('button', { name: 'Previous question' })).toBeNull()
})

test('changing an answer drops the ones it makes pointless and keeps the rest', async () => {
  const { user } = await finish()
  await user.click(click('Change: Who pays your rent?'))
  await heading('Who pays your rent?')
  await user.click(click(/i don’t rent/i))
  await heading('Check your answers') // the other answers still stand
  expect(screen.queryByText('Is your landlord a council?')).toBeNull()
  screen.getByText('€100 or more')
})

test('the answers survive a look at another page, and can be cleared', async () => {
  const { user } = await finish()
  await user.click(screen.getAllByRole('link', { name: 'GrantEd' })[0])
  await user.click((await screen.findAllByRole('link', { name: 'Find my support' }))[0])
  await heading('Check your answers')
  await user.click(click('Clear my answers and start again'))
  await heading('Who pays your rent?')
  expect(click('I do').getAttribute('aria-pressed')).toBe('false')
})

test('a failed request keeps the answer, and tapping it again tries again', async () => {
  const { user } = open('/assessment')
  await heading('Who pays your rent?')
  network.mockRejectedValueOnce(new TypeError('Failed to fetch'))
  await user.click(click('I do'))
  await screen.findByText(/can't reach grantEd.*still here/i)
  expect(click('I do').getAttribute('aria-pressed')).toBe('true')
  await user.click(click('I do'))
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
  network.mockImplementation(async () =>
    Response.json({ questions: [], unneeded: [], still_possible: [] }),
  )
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

  screen.getByText((words) => words.startsWith(RESULTS.notice))
  const sections = screen.getAllByRole('heading', { level: 2 }).map((item) => item.textContent)
  expect(sections).toEqual([
    'Likely eligible (1)',
    'Fits you, but closed (1)',
    'More information needed (1)',
    'Only if an exception applies (1)',
    'Didn’t match',
    'Stuck? Ask your college',
  ])
  screen.getByText(/^We left out 2 schemes that are only for\s+students at other colleges/)
  screen.getByRole('link', { name: /^College A’s page on money/ })

  screen.getByText('Moving there to study doesn’t count.')

  screen.getByText('Moving there to study doesn’t count.')

  // Still nothing outside this tab's memory.
  expect(router.state.location).toMatchObject({ pathname: '/results', search: '', state: null })
  expect(localStorage).toHaveLength(0)
  expect(sessionStorage).toHaveLength(0)
})

test('a card says if it’s still open, why it’s there and what’s left to check', async () => {
  const { user } = await finish()
  await user.click(click('See my results'))
  await heading('Your results')

  const grant = within(screen.getByRole('article', { name: 'Grant E' }))
  grant.getByText('Provider A. Hardship fund, 2026-27')
  grant.getByText('Closed on 5 November 2026', { selector: 'dd strong' })
  grant.getByText(/still apply late/)
  grant.getByText('Your college decides how much.')
  grant.getByRole('heading', { name: 'Still to check' })
  grant.getByText(/The college decides/)
  grant.getByText(/how GrantEd reads the page/)
  grant.getByText('Full-time students can apply.')
  expect(grant.getAllByRole('link', { name: /^Provider A: who can apply/ })).toHaveLength(2)
  grant.getByText(/checked this against the official pages on\s+25 December 2026/)
  const apply = grant.getByRole('link', { name: /^Where to apply for Grant E/ })
  expect(apply.getAttribute('target')).toBe('_blank') // the results are only in this tab
  expect(apply.getAttribute('href')).toBe('https://example.org/a/apply')

  await user.click(screen.getByText('See Credit B')) // folded, because it's a long shot
  const credit = within(screen.getByRole('article', { name: 'Credit B' }))
  credit.getByText(/claimed by your parent/)
  credit.getByText(/comes off an Income Tax bill/)
  credit.getByRole('heading', { name: 'What doesn’t fit' })
  credit.getByText('You live in Northern Ireland.')
  credit.getByRole('heading', { name: 'Exceptions that might apply' })
})

test('a scheme that didn’t match says why, unless a parent can claim it', async () => {
  const { user } = await finish()
  await user.click(click('See my results'))
  await screen.findByText('See why this one didn’t match')
  screen.getByText('Bursary D')
  screen.getByText('What doesn’t fit: You study full-time.')
  expect(screen.getAllByText('Credit B')).toHaveLength(1)
})

test('a skipped question can be answered from the result it would settle', async () => {
  const { user } = open('/assessment')
  await heading('Who pays your rent?')
  await user.click(click('I do'))
  await heading('Is your landlord a council?')
  await user.click(click('Not sure'))
  await heading('How many children?')
  await user.click(click('See results so far'))
  await user.click(await screen.findByRole('link', { name: 'Is your landlord a council?' }))
  await waitFor(async () =>
    expect(document.activeElement).toBe(await heading('Is your landlord a council?')),
  )
})

test('results can be seen early, and the questions carry on from there', async () => {
  const { user } = open('/assessment')
  await heading('Who pays your rent?')
  expect(screen.queryByRole('button', { name: 'See results so far' })).toBeNull()
  await user.click(click('I do'))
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
  screen.getByRole('link', { name: 'See what fits you' })
  expect(network).not.toHaveBeenCalled()
})

test('when nothing matches, it says so', async () => {
  const { user } = await finish()
  const none = RESULTS.results.map((result): Result => ({
    ...result,
    group: 'not_matched',
    needs_exception: false,
  }))
  network.mockResolvedValueOnce(Response.json({ ...RESULTS, results: none }))
  await user.click(click('See my results'))
  await screen.findByText(/none of the schemes GrantEd checks match/i)
  expect(screen.queryByRole('article')).toBeNull()
})

test('a scheme just over the limit is shown in full, and says to ask', async () => {
  const { user } = await finish()
  const over: Result = { ...RESULT, group: 'not_matched', near_limit: true }
  const other: Result = { ...CREDIT, group: 'not_matched' }
  const reply = { ...RESULTS, results: [over, other], elsewhere: 1, money_page: null }
  network.mockResolvedValueOnce(Response.json(reply))
  await user.click(click('See my results'))
  const section = await screen.findByRole('region', { name: 'Over the income limit (1)' })
  within(section).getByText(/ask the provider before you give up on it/)
  within(section).getByRole('article', { name: 'Fund A' })
  screen.getByText('See why this one didn’t match')
  screen.getByText(/^We left out 1 scheme that’s only for/)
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
  await user.click(screen.getAllByRole('link', { name: /All schemes/ })[0])
  await waitFor(() => expect(answers).toHaveLength(2))
  expect(network.mock.calls.at(-2)?.[1]?.signal?.aborted).toBe(true)
  answers[1](Response.json([]))
  await heading('Schemes')
})
