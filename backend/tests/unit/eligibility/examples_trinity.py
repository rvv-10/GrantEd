"""Made-up students for Trinity College Dublin's own awards (see test_example_students.py)."""

from app.eligibility.evaluate import Profile
from tests.unit.eligibility.students import (
    AT_UCD,
    CHECK,
    FITS,
    NO,
    PART_TIME,
    POSTGRADUATE,
    Examples,
    each,
)

AT_TRINITY = AT_UCD | {"college": "tcd"}  # a first-year on a 3-year honours degree
PAST_FIRST_YEAR = AT_TRINITY | {"is_first_year": False}
A_WOMAN = {"is_woman": True}
MASTERS = AT_TRINITY | POSTGRADUATE | {"fee_status": "eu"}  # starting this year

ELSEWHERE = [({"college": "ucd"}, NO), ({"college": "other"}, NO)]
EVERYONE_AT_TRINITY = [
    *ELSEWHERE,
    (PART_TIME, FITS),
    (POSTGRADUATE, FITS),
    ({"is_first_year": False}, FITS),
    ({"fee_status": "international"}, FITS),
]
ANY_UNDERGRADUATE = [
    *ELSEWHERE,
    ({"study_level": "postgraduate"}, NO),
    (PART_TIME, FITS),
    ({"is_first_year": False}, FITS),
    ({"fee_status": "international"}, FITS),
]
# "Junior Fresh" is first year.
FIRST_YEARS = [
    *ELSEWHERE,
    ({"study_level": "postgraduate"}, NO),
    ({"is_first_year": False}, NO),
    (PART_TIME, FITS),
]
# "Senior Fresh" is second year, and "Sophister" is third or fourth.
LATER_YEARS = [
    *ELSEWHERE,
    ({"study_level": "postgraduate"}, NO),
    ({"is_first_year": True}, NO),
    (PART_TIME, FITS),
]
WOMEN_ONLY = [({"is_woman": False}, NO)]
FULL_TIME_MASTERS = [
    *ELSEWHERE,
    ({"study_level": "undergraduate"}, NO),
    ({"is_first_year": False}, NO),
    (PART_TIME, NO),
]
NEW_POSTGRADUATES = [
    *ELSEWHERE,
    ({"study_level": "undergraduate"}, NO),
    ({"is_first_year": False}, NO),
    ({"fee_status": "international"}, FITS),
]


def award(name: str, student: Profile, *cases: tuple[Profile, str]) -> Examples:
    return {f"sch-roi-tcd-{name} 2026-27 student": (student, list(cases))}


EXAMPLES: Examples = {
    # Money trouble. "These are guides, not hard barriers", so income never gives a no.
    **award("bursaries", AT_TRINITY, *ANY_UNDERGRADUATE),
    **award("hardship", AT_TRINITY, *EVERYONE_AT_TRINITY, ({"is_repeating": True}, FITS)),
    **award("levy-waiver", AT_TRINITY, *EVERYONE_AT_TRINITY),
    **award("law-fund", AT_TRINITY, *EVERYONE_AT_TRINITY),
    **award("religion", AT_TRINITY, *EVERYONE_AT_TRINITY),
    **award("minchin", AT_TRINITY, *ANY_UNDERGRADUATE),
    **award(
        "mackay-wilson",
        PAST_FIRST_YEAR | A_WOMAN,
        *ELSEWHERE,
        *WOMEN_ONLY,
        ({"is_first_year": True}, NO),
        (POSTGRADUATE, FITS),
    ),
    **award(
        "disability-rooms",
        AT_TRINITY | {"has_disability_affecting_study": True},
        *EVERYONE_AT_TRINITY,
        ({"has_disability_affecting_study": False}, NO),
    ),
    # The Trinity Access Programmes
    **award("tap-scholarship", AT_TRINITY, *FIRST_YEARS),
    **award("laidlaw", AT_TRINITY | A_WOMAN, *FIRST_YEARS, *WOMEN_ONLY),
    **award("traveller", AT_TRINITY, *EVERYONE_AT_TRINITY),
    **award("plunkett", AT_TRINITY | A_WOMAN, *ANY_UNDERGRADUATE, *WOMEN_ONLY),
    **award("boland-budd", AT_TRINITY | A_WOMAN, *ANY_UNDERGRADUATE, *WOMEN_ONLY),
    **award(
        "sanctuary",
        AT_TRINITY | {"citizenship": "other", "fee_status": "international"},
        *ELSEWHERE,
        ({"study_level": "postgraduate"}, NO),
        ({"is_first_year": False}, NO),
        (PART_TIME, NO),
        ({"course_nfq_level": 7}, NO),
        ({"course_nfq_level": 9}, NO),
    ),
    # Scholarships for undergraduates
    **award(
        "titanic",
        AT_TRINITY | {"ordinary_residence": "NI", "citizenship": "uk"},
        *FIRST_YEARS,
        ({"citizenship": "irish"}, FITS),
        *each("ordinary_residence", "ROI", "GB", "other", gives=NO),
    ),
    **award("foundation", PAST_FIRST_YEAR, *LATER_YEARS),
    **award("sizarship", AT_TRINITY, *FIRST_YEARS),
    **award("reid", AT_TRINITY, *FIRST_YEARS),
    **award("kinsella", PAST_FIRST_YEAR, *LATER_YEARS),
    **award("ekenhead", PAST_FIRST_YEAR, *ELSEWHERE, ({"study_level": "postgraduate"}, NO)),
    **award("gwynn-prize", PAST_FIRST_YEAR | A_WOMAN, *LATER_YEARS, *WOMEN_ONLY),
    **award("skeffington", PAST_FIRST_YEAR, *LATER_YEARS),
    **award("begley", PAST_FIRST_YEAR, *ELSEWHERE),
    **award("bigger", PAST_FIRST_YEAR, *ELSEWHERE),
    **award("temple", AT_TRINITY | A_WOMAN, *ELSEWHERE, *WOMEN_ONLY),
    # Sport
    **award("sport", AT_TRINITY, *EVERYONE_AT_TRINITY),
    **award("gaa-football", AT_TRINITY, *ANY_UNDERGRADUATE),
    **award("gaa-gpa", MASTERS, *ELSEWHERE, ({"study_level": "undergraduate"}, NO)),
    # Its page says two different things about postgraduates.
    **award("rowing", AT_TRINITY, *ELSEWHERE, (PART_TIME, FITS), (POSTGRADUATE, CHECK)),
    # Taught postgraduate courses
    **award(
        "european",
        MASTERS,
        *FULL_TIME_MASTERS,
        ({"fee_status": "free_fees"}, FITS),
        ({"fee_status": "international"}, NO),
    ),
    **award("e3", MASTERS, *FULL_TIME_MASTERS, ({"fee_status": "international"}, FITS)),
    **award("maxwell", MASTERS, *NEW_POSTGRADUATES, (PART_TIME, FITS)),
    **award("law-finance", MASTERS, *FULL_TIME_MASTERS, ({"fee_status": "international"}, FITS)),
    **award("economics", MASTERS, *FULL_TIME_MASTERS),
    **award(
        "clancy",
        MASTERS | A_WOMAN,
        *NEW_POSTGRADUATES,
        *WOMEN_ONLY,
        (PART_TIME, FITS),
        *each("citizenship", "uk", "eu_eea_swiss", "other", gives=NO),
    ),
    **award(
        "loyola",
        MASTERS,
        *ELSEWHERE,
        ({"study_level": "undergraduate"}, NO),
        (PART_TIME, FITS),
    ),
    **award("ise", MASTERS, *FULL_TIME_MASTERS, ({"fee_status": "international"}, FITS)),
    # The MBA. All but one take full-time and part-time students.
    **award("mba-merit", MASTERS, *NEW_POSTGRADUATES, (PART_TIME, FITS)),
    **award("mba-30club", MASTERS | A_WOMAN, *NEW_POSTGRADUATES, *WOMEN_ONLY, (PART_TIME, FITS)),
    **award("mba-mcdermott", MASTERS, *NEW_POSTGRADUATES, (PART_TIME, FITS)),
    **award("mba-impact", MASTERS, *NEW_POSTGRADUATES, (PART_TIME, FITS)),
    **award("mba-alumni", MASTERS, *NEW_POSTGRADUATES, (PART_TIME, FITS)),
    **award(
        "mba-cunningham", MASTERS | PART_TIME, *NEW_POSTGRADUATES, ({"study_mode": "full_time"}, NO)
    ),
}
