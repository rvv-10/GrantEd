"""Made-up students for TU Dublin's own awards (see test_example_students.py).

Most awards name a few courses, or a year other than the first. No question asks about those yet, so
the records leave them as checks, and the examples test only what a student is asked.
"""

from app.eligibility.evaluate import Profile
from tests.unit.eligibility.students import (
    AT_UCD,
    FITS,
    NO,
    PART_TIME,
    POSTGRADUATE,
    Examples,
    each,
)

AT_TUDUBLIN = AT_UCD | {"college": "tudublin"}
PAST_FIRST_YEAR = {"is_first_year": False}
WOMAN = {"is_woman": True}

ELSEWHERE = each("college", "ucd", "qub", gives=NO)
POSTGRADUATES_CANT = [(POSTGRADUATE, NO)]
UNDERGRADUATES_CANT = [({"study_level": "undergraduate"}, NO)]
FIRST_YEARS_ONLY = [(PAST_FIRST_YEAR, NO)]
NOT_FIRST_YEARS = [({"is_first_year": True}, NO)]
WOMEN_ONLY = [({"is_woman": False}, NO)]

FIRST_YEAR_UNDERGRADUATE = (AT_TUDUBLIN, [*ELSEWHERE, *POSTGRADUATES_CANT, *FIRST_YEARS_ONLY])
LATER_UNDERGRADUATE = (
    AT_TUDUBLIN | PAST_FIRST_YEAR,
    [*ELSEWHERE, *POSTGRADUATES_CANT, *NOT_FIRST_YEARS],
)
# First years can apply, or the page asks for a year of the course that no question covers.
UNDERGRADUATE_IN_ANY_YEAR = (
    AT_TUDUBLIN,
    [*ELSEWHERE, *POSTGRADUATES_CANT, (PAST_FIRST_YEAR, FITS)],
)
POSTGRADUATE_ONLY = (AT_TUDUBLIN | POSTGRADUATE, [*ELSEWHERE, *UNDERGRADUATES_CANT])


def anyone_at_tudublin(*also: Profile) -> tuple[Profile, list[tuple[Profile, str]]]:
    return AT_TUDUBLIN, [*ELSEWHERE, *((change, FITS) for change in also)]


EXAMPLES: Examples = {
    # "open to the entire student body, including our apprentices and international students"
    "sch-roi-tud-ecf 2026-27 student": anyone_at_tudublin(
        POSTGRADUATE, PART_TIME, {"fee_status": "international", "citizenship": "other"}
    ),
    # "any full-time or part-time student", on a research degree
    "sch-roi-tud-research-fund 2026-27 student": (
        AT_TUDUBLIN | POSTGRADUATE,
        [*ELSEWHERE, *UNDERGRADUATES_CANT, (PART_TIME, FITS)],
    ),
    "sch-roi-tud-enterprise 2026-27 student": anyone_at_tudublin(),
    # "any TU Dublin undergraduate or postgraduate programme"
    "sch-roi-tud-sport 2026-27 student": anyone_at_tudublin(POSTGRADUATE, PAST_FIRST_YEAR),
    "sch-roi-tud-internship 2026-27 student": (
        AT_TUDUBLIN | PAST_FIRST_YEAR,
        [*ELSEWHERE, *POSTGRADUATES_CANT, *NOT_FIRST_YEARS, (PART_TIME, NO)],
    ),
    # "any of our Level 9 taught Masters programmes"
    "sch-roi-tud-alumni-fee 2026-27 student": (
        AT_TUDUBLIN | POSTGRADUATE,
        [*ELSEWHERE, *UNDERGRADUATES_CANT, *each("course_nfq_level", 8, 10, gives=NO)],
    ),
    "sch-roi-tud-linesight 2026-27 student": FIRST_YEAR_UNDERGRADUATE,
    "sch-roi-tud-fortivum 2026-27 student": FIRST_YEAR_UNDERGRADUATE,
    "sch-roi-tud-panelto 2026-27 student": (AT_TUDUBLIN, [*ELSEWHERE, *FIRST_YEARS_ONLY]),
    "sch-roi-tud-henderson 2026-27 student": UNDERGRADUATE_IN_ANY_YEAR,
    "sch-roi-tud-elliott 2026-27 student": UNDERGRADUATE_IN_ANY_YEAR,
    "sch-roi-tud-wallace 2026-27 student": UNDERGRADUATE_IN_ANY_YEAR,
    # A one-year course can be someone's first year and their final year.
    "sch-roi-tud-rhomberg 2026-27 student": UNDERGRADUATE_IN_ANY_YEAR,
    "sch-roi-tud-sirus 2026-27 student": (
        AT_TUDUBLIN,
        [*ELSEWHERE, *POSTGRADUATES_CANT, (PART_TIME, NO), (PAST_FIRST_YEAR, FITS)],
    ),
    "sch-roi-tud-intel 2026-27 student": LATER_UNDERGRADUATE,
    "sch-roi-tud-jones 2026-27 student": LATER_UNDERGRADUATE,
    "sch-roi-tud-lee-hotels 2026-27 student": LATER_UNDERGRADUATE,
    "sch-roi-tud-john-paul 2026-27 student": (
        AT_TUDUBLIN | PAST_FIRST_YEAR,
        [*ELSEWHERE, *NOT_FIRST_YEARS],
    ),
    # One is for undergraduates and one is for postgraduates.
    "sch-roi-tud-intel-trailblazher 2026-27 student": (
        AT_TUDUBLIN | WOMAN,
        [*ELSEWHERE, *WOMEN_ONLY, *FIRST_YEARS_ONLY, (POSTGRADUATE, FITS)],
    ),
    "sch-roi-tud-esb-trailblazher 2026-27 student": (
        AT_TUDUBLIN | WOMAN,
        [*ELSEWHERE, *WOMEN_ONLY, *FIRST_YEARS_ONLY, *POSTGRADUATES_CANT],
    ),
    "sch-roi-tud-schneider 2026-27 student": (
        AT_TUDUBLIN | WOMAN | PAST_FIRST_YEAR,
        [*ELSEWHERE, *WOMEN_ONLY, *NOT_FIRST_YEARS],
    ),
    # "completed at least one semester", so a first-year can qualify too
    "sch-roi-tud-huawei 2026-27 student": (
        AT_TUDUBLIN | WOMAN,
        [*ELSEWHERE, *WOMEN_ONLY, *POSTGRADUATES_CANT, (PAST_FIRST_YEAR, FITS)],
    ),
    # The list has bachelor degrees and a Masters.
    "sch-roi-tud-barrett 2026-27 student": anyone_at_tudublin(POSTGRADUATE),
    # Two of its four courses are part-time.
    "sch-roi-tud-omara-walsh 2026-27 student": (
        AT_TUDUBLIN | POSTGRADUATE,
        [*ELSEWHERE, *UNDERGRADUATES_CANT, (PART_TIME, FITS)],
    ),
    "sch-roi-tud-maria-wallace 2027-28 student": POSTGRADUATE_ONLY,
}
