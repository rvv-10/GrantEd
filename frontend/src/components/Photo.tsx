import campusDark from '../assets/photos/campus-dark.webp'
import deadlineDark from '../assets/photos/deadline-dark.webp'
import deadline from '../assets/photos/deadline.webp'
import familyDark from '../assets/photos/family-dark.webp'
import family from '../assets/photos/family.webp'
import heroDark from '../assets/photos/hero-dark.webp'
import matureDark from '../assets/photos/mature-dark.webp'
import mature from '../assets/photos/mature.webp'
import moneyDark from '../assets/photos/money-dark.webp'
import money from '../assets/photos/money.webp'
import rentDark from '../assets/photos/rent-dark.webp'
import rent from '../assets/photos/rent.webp'
import supportDark from '../assets/photos/support-dark.webp'

/** `-dark` is graded for petrol panels. Who took each one is in assets/photos/README.md. */
const PHOTOS = {
  'campus-dark': campusDark,
  deadline,
  'deadline-dark': deadlineDark,
  family,
  'family-dark': familyDark,
  'hero-dark': heroDark,
  mature,
  'mature-dark': matureDark,
  money,
  'money-dark': moneyDark,
  rent,
  'rent-dark': rentDark,
  'support-dark': supportDark,
}
export type PhotoName = keyof typeof PHOTOS

type Props = { name: PhotoName; className?: string; first?: boolean }

/** A picture that sets the mood. The words beside it say everything, so its alt text is empty. */
export function Photo({ name, className, first }: Props) {
  return (
    <span className={`photo ${className ?? ''}`}>
      <img
        src={PHOTOS[name]}
        alt=""
        decoding="async"
        loading={first ? 'eager' : 'lazy'}
        fetchPriority={first ? 'high' : undefined}
      />
    </span>
  )
}
