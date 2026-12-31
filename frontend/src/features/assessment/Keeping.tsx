import { useAnswers } from './AssessmentProvider'
import styles from './Keeping.module.css'

/** Where the answers are now, and a way to delete them before the tab closes. */
export function Keeping({ canDelete = false }: { canDelete?: boolean }) {
  const { progress, deleteAnswers } = useAnswers()
  return (
    <p className={styles.keeping}>
      Your answers stay in this tab until you close it.{' '}
      {canDelete && progress.steps.length > 0 && (
        <button type="button" onClick={deleteAnswers}>
          Delete my answers
        </button>
      )}
    </p>
  )
}
