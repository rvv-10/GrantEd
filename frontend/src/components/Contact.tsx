import { EMAIL } from '../notice'

/** The address in full, because not everyone's browser opens an email app. */
export function Contact({ about }: { about?: string }) {
  const subject = about ? `?subject=${encodeURIComponent(about)}` : ''
  return (
    <a href={`mailto:${EMAIL}${subject}`} className="address">
      {EMAIL}
    </a>
  )
}
