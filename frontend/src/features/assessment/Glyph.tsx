import { Island } from '../../components/Island'
import type { Question } from '../../services/api'
import styles from './Assessment.module.css'

const HOUSE = 'M20 5l15 13v17H5V18z'

/** Is this answer drawn as a map? Its tile is taller. */
export function isMap({ name }: Question, value: unknown): value is 'ROI' | 'NI' {
  const isPlace = name === 'ordinary_residence' || name === 'study_jurisdiction'
  return isPlace && (value === 'ROI' || value === 'NI')
}

/** A small drawing of an answer, for the few questions where one helps. The words say the same. */
export function Glyph({ question, index }: { question: Question; index: number }) {
  const { name, choices } = question
  const { value } = choices[index]
  if (isMap(question, value)) return <Island lit={value} className={styles.map} />
  const drawing = draw(name, value, index / (choices.length - 1))
  return drawing ? (
    <svg className={styles.glyph} viewBox="0 0 40 40" aria-hidden="true">
      {drawing}
    </svg>
  ) : null
}

/** `share` is how far down the list the answer is, from 0 to 1. */
function draw(name: string, value: unknown, share: number) {
  switch (name) {
    case 'study_level':
      return (
        <>
          <path data-lit={value === 'postgraduate'} d="M20 5l16 7-16 7-16-7z" />
          <path data-lit d={`M20 ${value === 'postgraduate' ? 15 : 12}l16 7-16 7-16-7z`} />
        </>
      )
    case 'study_mode':
      return (
        <>
          <circle data-lit={value === 'full_time'} cx="20" cy="20" r="16" />
          {value === 'part_time' && <path data-lit d="M20 4a16 16 0 0 1 0 32z" />}
        </>
      )
    case 'is_first_year':
      return <Bars isLit={(bar) => (value ? bar === 0 : bar > 0)} />
    case 'household_income_eur':
    case 'household_income_gbp':
      return <Bars isLit={(bar) => bar <= Math.round(share * 3)} />
    case 'rent_payer':
      return (
        <>
          <path d={HOUSE} />
          {value === 'student' && (
            <>
              <circle data-lit cx="20" cy="20" r="4.5" />
              <path data-lit d="M11 35a9 9 0 0 1 18 0z" />
            </>
          )}
          {(value === 'parent' || value === 'other') && (
            <>
              <circle data-lit cx="14.5" cy="20" r="4" />
              <path data-lit d="M7 35a7.5 7.5 0 0 1 15 0z" />
              <circle data-lit cx="27" cy="23" r="3.3" />
              <path data-lit d="M23.5 35a5 5 0 0 1 9 0z" />
            </>
          )}
        </>
      )
    default:
      return null
  }
}

function Bars({ isLit }: { isLit: (bar: number) => boolean }) {
  return [0, 1, 2, 3].map((bar) => (
    <rect
      key={bar}
      data-lit={isLit(bar)}
      x={3 + bar * 9}
      y={28 - bar * 7}
      width="7"
      height={9 + bar * 7}
      rx="3"
    />
  ))
}
