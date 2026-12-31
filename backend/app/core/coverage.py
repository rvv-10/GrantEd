"""Where GrantEd is open: the Republic of Ireland first (ADR 0011).

The records and the engine cover Northern Ireland too, and the admin page still shows them. To open
there, empty the two LATER sets, add NI to OPEN_IN, and settle what docs/compliance.md says about
UK law first.
"""

from app.core.vocabulary import Jurisdiction

OPEN_IN = frozenset({Jurisdiction.ROI})
# Awards at a college in the Republic, but only for students who live in Northern Ireland.
SCHEMES_FOR_LATER = frozenset({"SCH-ROI-TCD-EKENHEAD", "SCH-ROI-TCD-TITANIC"})
# Left out of the choices. A student there picks "Another college", and is then asked where it is.
COLLEGES_FOR_LATER = frozenset({"qub"})
