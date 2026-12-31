import type { Answers, Choice, NextQuestions, Question } from '../../services/api'

/** Both are left out of the request, so the engine treats them the same: as "we don't know". */
export type Skip = 'not_sure' | 'rather_not_say'
type Value = Choice['value'] | number
export type Answer = { value: Value } | { skipped: Skip }
/** One question that has been dealt with. */
export type Step = { question: Question; answer: Answer }

export const SKIP_WORDS: Record<Skip, string> = {
  not_sure: 'Not sure',
  rather_not_say: 'Prefer not to say',
}

/**
 * What to send: a skipped question is left out, never sent as a no. The form takes an answer about
 * health only once the student has agreed to its use, so having one means they did.
 */
export function toAnswers(steps: Step[]): Answers {
  const given = steps.flatMap(({ question, answer }) =>
    'value' in answer ? [{ question, value: answer.value }] : [],
  )
  return {
    ...Object.fromEntries(given.map(({ question, value }) => [question.name, value])),
    ...(given.some(({ question }) => question.needs_consent) && { agrees_to_health_use: true }),
  }
}

/** Answer a question, in place if it was answered before. */
export function withAnswer(steps: Step[], step: Step): Step[] {
  const index = steps.findIndex(({ question }) => question.name === step.question.name)
  return index === -1 ? [...steps, step] : steps.with(index, step)
}

/** Drop the answers that no longer apply, now that the API has seen the latest ones. */
export function tidy(steps: Step[], { questions, unneeded }: NextQuestions): Step[] {
  const open = new Set(questions.map(({ name }) => name))
  return steps.filter(({ question: { name }, answer }) => {
    if ('value' in answer) return !unneeded.includes(name) && !open.has(name)
    return open.has(name) // a skipped question that can't change anything now
  })
}

/** The questions left to show: still worth asking, and not already skipped. */
export function remaining(steps: Step[], questions: Question[]): Question[] {
  const done = new Set(steps.map(({ question }) => question.name))
  return questions.filter(({ name }) => !done.has(name))
}

export function inWords({ question, answer }: Step): string {
  if ('skipped' in answer) return SKIP_WORDS[answer.skipped]
  return (
    question.choices.find((choice) => isSame(choice.value, answer.value))?.label ??
    String(answer.value)
  )
}

/** An income band is an object, so `===` would never find the one that was picked. */
export function isSame(one: Value, other: Value): boolean {
  if (typeof one === 'object' && typeof other === 'object') {
    return one.low === other.low && one.high === other.high
  }
  return one === other
}

/** The number typed, or why it can't be used. */
export function readNumber(typed: string, lowest: number, highest: number): number | string {
  const text = typed.trim()
  if (text === '') return 'Enter a number, or choose “Not sure”.'
  if (/^\d+[.,]\d+$/.test(text)) return 'Enter a whole number, without a decimal point.'
  if (!/^\d{1,9}$/.test(text)) return 'Use digits only, with no words, spaces or symbols.'
  const number = Number(text)
  if (number < lowest || number > highest) return `Enter a number from ${lowest} to ${highest}.`
  return number
}

/** One part of the questionnaire. `first` is null until one of its questions has been dealt with. */
export type Part = { topic: string; first: number | null; share: number }

/**
 * The number of questions still open is a worst case, and scares people off. The parts don't, so
 * that's what a student sees.
 */
export function partsOf(steps: Step[], left: Question[]): Part[] {
  const done = steps.map(({ question }) => question.topic)
  const open = left.map(({ topic }) => topic)
  return [...new Set([...done, ...open])].map((topic) => {
    const answered = done.filter((other) => other === topic).length
    const waiting = open.filter((other) => other === topic).length
    const first = done.indexOf(topic)
    return { topic, first: first === -1 ? null : first, share: answered / (answered + waiting) }
  })
}
