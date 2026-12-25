import { useEffect, useRef, useState } from 'react'
import { useNavigation } from 'react-router'
import { MESSAGES } from '../../components/messages'
import { ApiError } from '../../services/api'
import styles from './Assessment.module.css'

/** Does the sending, and stops when the signal says the student has moved on. */
export type Work = (signal: AbortSignal) => Promise<void>

/**
 * Sends one request at a time. `status` goes on the page: it says if a reply is slow or a request
 * failed. A failure changes nothing else, so pressing the button again is a safe way to retry.
 */
export function useSend() {
  const [isSending, setIsSending] = useState(false)
  const [problem, setProblem] = useState<string | null>(null)
  const request = useRef<AbortController>(null)
  const isLeaving = useNavigation().state !== 'idle'

  // Leaving cancels the request, so a late reply can't pull the student back here.
  useEffect(() => {
    if (isLeaving) request.current?.abort()
    return () => request.current?.abort()
  }, [isLeaving])

  async function send(work: Work) {
    if (isSending) return // a second click
    const controller = new AbortController()
    request.current = controller
    setProblem(null)
    setIsSending(true)
    try {
      await work(controller.signal)
    } catch (error) {
      setIsSending(false)
      if (controller.signal.aborted) return
      const { title, advice } = MESSAGES[error instanceof ApiError ? error.problem : 'unexpected']
      setProblem(`${title}. ${advice} Your answers so far are still here.`)
    }
  }

  const status = (
    <>
      <output className={styles.sending}>{isSending && <span>Checking…</span>}</output>
      <p role="alert" className={problem ? styles.mistake : undefined}>
        {problem}
      </p>
    </>
  )
  return { isSending, send, status }
}
