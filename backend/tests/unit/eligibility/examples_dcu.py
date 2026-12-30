"""Made-up students for Dublin City University's own awards (see test_example_students.py)."""

from tests.unit.eligibility.students import (
    AT_UCD,
    FITS,
    NO,
    PART_TIME,
    POSTGRADUATE,
    Examples,
    each,
)

# DCU is a public university in the same national schemes as UCD, so only the college changes.
AT_DCU = AT_UCD | {"college": "dcu", "age_on_1_january_of_entry_year": 18, "is_woman": True}
ELSEWHERE = each("college", "ucd", "tcd", "tudublin", "maynooth", "qub", "other", gives=NO)
A_MASTERS = AT_DCU | POSTGRADUATE | {"is_first_year": True}
NOT_A_WOMAN = ({"is_woman": False}, NO)

EXAMPLES: Examples = {
    # "Students who are repeating a year or semester on medical grounds or due to pregnancy". The
    # page has no rule about level, hours, fees or where a student is from.
    "sch-roi-dcu-remission 2026-27 student": (
        AT_DCU | {"is_repeating": True, "is_first_year": False},
        [
            *ELSEWHERE,
            ({"is_repeating": False}, NO),
            (POSTGRADUATE, FITS),
            (PART_TIME, FITS),
            ({"fee_status": "international"}, FITS),
        ],
    ),
    # "Currently registered first year DCU students (Undergraduate only)"
    "sch-roi-dcu-firstyear 2026-27 student": (
        AT_DCU,
        [*ELSEWHERE, (POSTGRADUATE, NO), ({"is_first_year": False}, NO)],
    ),
    # "Be a first time first year undergraduate" and "Be under 23 on the 1st of January 2027".
    # HEAR's rule about living in the Republic is only a check, so a Belfast student isn't told no.
    "sch-roi-dcu-accommodation 2026-27 student": (
        AT_DCU,
        [
            *ELSEWHERE,
            (POSTGRADUATE, NO),
            ({"is_first_year": False}, NO),
            ({"age_on_1_january_of_entry_year": 22}, FITS),
            ({"age_on_1_january_of_entry_year": 23}, NO),
            ({"ordinary_residence": "NI"}, FITS),
        ],
    ),
    "sch-roi-dcu-access 2026-27 student": (
        AT_DCU,
        [*ELSEWHERE, (POSTGRADUATE, NO), ({"is_first_year": False}, FITS)],
    ),
    # "for DCU Access students pursuing Master's-level studies". Being an Access student is a check.
    "sch-roi-dcu-access-pg 2026-27 student": (
        A_MASTERS,
        [*ELSEWHERE, ({"study_level": "undergraduate"}, NO), (PART_TIME, FITS)],
    ),
    # "DCU offers postgraduate scholarships only", for people in protection, with refugee status or
    # with permission to remain. No Irish citizen is in any of those groups.
    "sch-roi-dcu-sanctuary 2026-27 student": (
        A_MASTERS | {"citizenship": "other", "fee_status": "international"},
        [
            *ELSEWHERE,
            ({"study_level": "undergraduate"}, NO),
            ({"citizenship": "irish"}, NO),
            (PART_TIME, FITS),
        ],
    ),
    # "a citizen of Northern Ireland with a permanent home address in Northern Ireland". Many
    # people from there are Irish citizens, so citizenship never decides it.
    "sch-roi-dcu-mcaleese-ug 2026-27 student": (
        AT_DCU | {"ordinary_residence": "NI"},
        [
            *ELSEWHERE,
            (POSTGRADUATE, NO),
            *each("ordinary_residence", "ROI", "GB", "other", gives=NO),
            ({"citizenship": "uk"}, FITS),
        ],
    ),
    # The postgraduate award asks for no home address.
    "sch-roi-dcu-mcaleese-pg 2026-27 student": (
        A_MASTERS | {"ordinary_residence": "NI"},
        [
            *ELSEWHERE,
            ({"study_level": "undergraduate"}, NO),
            ({"ordinary_residence": "ROI"}, FITS),
            ({"citizenship": "uk"}, FITS),
            (PART_TIME, FITS),
        ],
    ),
    # "both current DCU students and prospective students", undergraduate or postgraduate
    "sch-roi-dcu-sport 2026-27 student": (
        AT_DCU,
        [*ELSEWHERE, (POSTGRADUATE, FITS), ({"is_first_year": False}, FITS)],
    ),
    # "Eligible students must be a DCU graduate", EU or not. "does not apply to repeat students"
    "sch-roi-dcu-alumni 2026-27 student": (
        A_MASTERS,
        [
            *ELSEWHERE,
            ({"study_level": "undergraduate"}, NO),
            ({"is_repeating": True}, NO),
            (PART_TIME, FITS),
            ({"is_first_year": False}, FITS),
            ({"fee_status": "international"}, FITS),
        ],
    ),
    # "must be female and applying to a part-time postgraduate programme"
    "sch-roi-dcu-30club-bus 2026-27 student": (
        A_MASTERS | PART_TIME,
        [
            *ELSEWHERE,
            NOT_A_WOMAN,
            ({"study_mode": "full_time"}, NO),
            ({"study_level": "undergraduate"}, NO),
        ],
    ),
    "sch-roi-dcu-30club-fec 2026-27 student": (
        A_MASTERS | PART_TIME,
        [
            *ELSEWHERE,
            NOT_A_WOMAN,
            ({"study_mode": "full_time"}, NO),
            ({"study_level": "undergraduate"}, NO),
        ],
    ),
    # "women in second and third year pursuing an undergraduate degree"
    "sch-roi-dcu-fidelity 2026-27 student": (
        AT_DCU | {"is_first_year": False},
        [*ELSEWHERE, NOT_A_WOMAN, ({"is_first_year": True}, NO), (POSTGRADUATE, NO)],
    ),
    # "Subject to EU fees status"
    "sch-roi-dcu-excel 2026-27 student": (
        A_MASTERS | {"fee_status": "eu"},
        [
            *ELSEWHERE,
            ({"study_level": "undergraduate"}, NO),
            ({"fee_status": "free_fees"}, FITS),
            ({"fee_status": "international"}, NO),
            (PART_TIME, FITS),
        ],
    ),
    # "one student (EU or non EU) each year in DCU's full-time MSc in Digital Marketing"
    "sch-roi-dcu-thompson 2026-27 student": (
        A_MASTERS,
        [
            *ELSEWHERE,
            ({"study_level": "undergraduate"}, NO),
            (PART_TIME, NO),
            ({"fee_status": "international"}, FITS),
        ],
    ),
    # "a full-time masters programme or the Executive MBA". The MBA's hours aren't a rule here.
    "sch-roi-dcu-gpa 2026-27 student": (
        A_MASTERS,
        [*ELSEWHERE, ({"study_level": "undergraduate"}, NO), (PART_TIME, FITS)],
    ),
}
