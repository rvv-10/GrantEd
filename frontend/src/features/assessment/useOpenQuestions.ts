import { useProgress } from './AssessmentProvider'

export type OpenQuestion = { name: string; words: string; position: number }

/** The API names a question by its field. Its words, and where to answer it, are already here. */
export function useOpenQuestions(names: string[]): OpenQuestion[] {
  const [{ steps, questions }] = useProgress()
  return (questions ?? [])
    .filter(({ name }) => names.includes(name))
    .map(({ name, question }) => {
      const skipped = steps.findIndex((step) => step.question.name === name)
      return { name, words: question, position: skipped === -1 ? steps.length : skipped }
    })
}
