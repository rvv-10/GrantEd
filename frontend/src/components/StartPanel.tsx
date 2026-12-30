import { Link } from 'react-router'
import { Icon } from './Icon'
import { Notched } from './Notched'
import { Photo, type PhotoName } from './Photo'
import styles from './StartPanel.module.css'

/** The last panel on a page that's for reading: one line, and the way in. */
export function StartPanel({ title, photo }: { title: string; photo: PhotoName }) {
  return (
    <Notched
      as="section"
      surface="petrol"
      className={styles.panel}
      behind={<Photo name={photo} className={styles.photo} />}
    >
      <h2>{title}</h2>
      <div className="corner-bottom">
        <Link to="/assessment" className="button lime large">
          Find my support <Icon sign="arrow" />
        </Link>
      </div>
    </Notched>
  )
}
