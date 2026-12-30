import { COLLEGES } from '../labels'

const { other: _, ...named } = COLLEGES
const colleges = new Intl.ListFormat('en-IE').format(Object.values(named))

/** What's here and what isn't, so nobody takes "no match" to mean "no help". */
export function Coverage() {
  return (
    <>
      <p>
        The main schemes for students in the Republic of Ireland and Northern Ireland, and some of
        the funds and scholarships at {colleges}.
      </p>
      <p>
        Not here yet: SUSI’s part-time grant, Northern Ireland’s Support Funds, and the awards at
        other colleges. If you don’t see something, that doesn’t mean it doesn’t exist, so ask your
        college too.
      </p>
    </>
  )
}
