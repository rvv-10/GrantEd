import { OPEN_COLLEGES } from '../labels'

const named = OPEN_COLLEGES.filter(([code]) => code !== 'other').map(([, name]) => name)
const colleges = new Intl.ListFormat('en-IE').format(named)

/** What's here and what isn't, so nobody takes "no match" to mean "no help". */
export function Coverage() {
  return (
    <>
      <p>
        The main schemes for students in the Republic of Ireland, and some of the funds and
        scholarships at {colleges}.
      </p>
      <p>
        Not here yet: Northern Ireland, SUSI’s part-time grant, and the awards at other colleges. If
        you don’t see something, that doesn’t mean it doesn’t exist, so ask your college too.
      </p>
    </>
  )
}
