"""Made-up students for Maynooth University's own awards (see test_example_students.py)."""

from tests.unit.eligibility.students import (
    AT_UCD,
    CHECK,
    EXCEPTION,
    FITS,
    NO,
    PART_TIME,
    POSTGRADUATE,
    Examples,
    each,
)

AT_MAYNOOTH = AT_UCD | {"college": "maynooth"}  # a first-year on a 3-year honours degree
PAST_FIRST_YEAR = AT_MAYNOOTH | {"is_first_year": False}
MASTERS = AT_MAYNOOTH | POSTGRADUATE | {"fee_status": "eu"}

ELSEWHERE = [({"college": "ucd"}, NO), ({"college": "other"}, NO)]
# "All registered students" on "a full or part time course of at least 1 year's duration leading to
# a Level 6-10 qualification".
ANY_REGISTERED_STUDENT = [
    *ELSEWHERE,
    (PART_TIME, FITS),
    (POSTGRADUATE, FITS),
    ({"course_nfq_level": 10}, FITS),
    ({"course_nfq_level": 6}, FITS),
    ({"course_nfq_level": 5}, NO),
    ({"course_length_years": 1}, FITS),
    ({"course_length_years": 0}, NO),
]
# "a full-time Level 8 qualification (undergraduate)", and no limit on who by nationality or fees.
FULL_TIME_LEVEL_8 = [
    *ELSEWHERE,
    (POSTGRADUATE, NO),
    ({"study_level": "postgraduate"}, NO),
    (PART_TIME, NO),
    ({"course_nfq_level": 7}, NO),
    ({"course_nfq_level": 9}, NO),
    ({"citizenship": "uk"}, FITS),
    ({"fee_status": "international"}, FITS),
]

EXAMPLES: Examples = {
    "sch-roi-mu-emergency 2026-27 student": (
        AT_MAYNOOTH,
        [
            *ANY_REGISTERED_STUDENT,
            ({"fee_status": "eu"}, FITS),
            ({"fee_status": "international"}, NO),
        ],
    ),
    "sch-roi-mu-loan 2026-27 student": (
        AT_MAYNOOTH,
        [*ANY_REGISTERED_STUDENT, ({"fee_status": "international"}, FITS)],
    ),
    "sch-roi-mu-food 2026-27 student": (
        AT_MAYNOOTH,
        [*ANY_REGISTERED_STUDENT, ({"fee_status": "international"}, FITS)],
    ),
    "sch-roi-mu-disability 2026-27 student": (
        AT_MAYNOOTH | {"has_disability_affecting_study": True},
        [
            *ELSEWHERE,
            ({"has_disability_affecting_study": False}, NO),
            ({"study_level": "postgraduate"}, NO),
            (PART_TIME, FITS),
            ({"is_first_year": False}, NO),
            ({"is_repeating": True}, NO),
            ({"course_nfq_level": 6}, FITS),
            ({"course_nfq_level": 5}, NO),
            ({"course_nfq_level": 9}, NO),
            ({"course_length_years": 2}, FITS),
            ({"course_length_years": 1}, NO),
            ({"residence_last_5_years": "uk_eu_eea_swiss"}, NO),
            *each("citizenship", "uk", "eu_eea_swiss", gives=FITS),
            ({"citizenship": "other"}, EXCEPTION),
        ],
    ),
    "sch-roi-mu-kickstart 2026-27 student": (
        AT_MAYNOOTH,
        [*ELSEWHERE, (POSTGRADUATE, FITS), (PART_TIME, FITS)],  # undergraduates only come first
    ),
    "sch-roi-mu-sanctuary 2026-27 student": (
        AT_MAYNOOTH | {"citizenship": "other", "fee_status": "international"},
        [
            *ELSEWHERE,
            (PART_TIME, NO),
            (POSTGRADUATE, FITS),
            ({"course_nfq_level": 9}, FITS),
            ({"course_nfq_level": 10}, NO),  # a PhD
            ({"is_first_year": False}, FITS),
        ],
    ),
    "sch-roi-mu-exile-pme 2026-27 student": (
        MASTERS | {"citizenship": "other"},
        [*ELSEWHERE, ({"study_level": "undergraduate"}, NO), (PART_TIME, NO)],
    ),
    "sch-roi-mu-entrance 2026-27 student": (
        AT_MAYNOOTH,
        [
            *ELSEWHERE,
            ({"study_level": "postgraduate"}, NO),
            ({"is_first_year": False}, NO),
            ({"citizenship": "uk", "residence_last_5_years": "uk_eu_eea_swiss"}, FITS),
        ],
    ),
    "sch-roi-mu-music-entrance 2026-27 student": (
        AT_MAYNOOTH,
        [*ELSEWHERE, ({"study_level": "postgraduate"}, NO), ({"is_first_year": False}, NO)],
    ),
    "sch-roi-mu-music-second 2026-27 student": (
        PAST_FIRST_YEAR,
        [*ELSEWHERE, ({"study_level": "postgraduate"}, NO), ({"is_first_year": True}, NO)],
    ),
    "sch-roi-mu-barrett 2026-27 student": (
        AT_MAYNOOTH,
        [*ELSEWHERE, ({"study_level": "postgraduate"}, NO), ({"is_first_year": False}, NO)],
    ),
    "sch-roi-mu-endress 2026-27 student": (
        PAST_FIRST_YEAR,
        [
            *ELSEWHERE,
            ({"study_level": "postgraduate"}, NO),
            (PART_TIME, NO),
            ({"is_first_year": True}, NO),
        ],
    ),
    "sch-roi-mu-glenveagh 2026-27 student": (
        PAST_FIRST_YEAR,
        # Two of Maynooth's pages say undergraduates and one adds Masters, so it's never a no.
        [*ELSEWHERE, (POSTGRADUATE, FITS), (PART_TIME, FITS)],
    ),
    "sch-roi-mu-mulligan 2026-27 student": (
        PAST_FIRST_YEAR,
        [*ELSEWHERE, ({"study_level": "postgraduate"}, NO), (PART_TIME, FITS)],
    ),
    "sch-roi-mu-oconnor 2026-27 student": (
        PAST_FIRST_YEAR | {"is_woman": True},
        [
            *ELSEWHERE,
            ({"is_woman": False}, NO),
            ({"study_level": "postgraduate"}, NO),
            ({"course_nfq_level": 7}, NO),
            ({"course_nfq_level": 9}, NO),
            (PART_TIME, FITS),
        ],
    ),
    "sch-roi-mu-sport 2026-27 student": (
        AT_MAYNOOTH,
        [*ELSEWHERE, (POSTGRADUATE, FITS), ({"is_first_year": False}, FITS)],
    ),
    "sch-roi-mu-gaa-pg 2026-27 student": (
        MASTERS,
        [*ELSEWHERE, ({"study_level": "undergraduate"}, NO)],
    ),
    "sch-roi-mu-foran 2026-27 student": (PAST_FIRST_YEAR, FULL_TIME_LEVEL_8),
    "sch-roi-mu-tracey 2026-27 student": (PAST_FIRST_YEAR, FULL_TIME_LEVEL_8),
    "sch-roi-mu-matheson 2026-27 student": (
        PAST_FIRST_YEAR,
        [*FULL_TIME_LEVEL_8, ({"is_first_year": True}, NO)],
    ),
    "sch-roi-mu-alg 2026-27 student": (
        PAST_FIRST_YEAR,
        [*FULL_TIME_LEVEL_8, ({"is_first_year": True}, NO)],
    ),
    "sch-roi-mu-law-pg 2026-27 student": (
        MASTERS,
        [
            *ELSEWHERE,
            ({"study_level": "undergraduate"}, NO),
            (PART_TIME, NO),
            ({"is_first_year": False}, NO),  # "an incoming postgraduate student"
            ({"citizenship": "uk"}, FITS),
        ],
    ),
    "sch-roi-mu-masters 2026-27 student": (
        MASTERS,
        [
            *ELSEWHERE,
            ({"study_level": "undergraduate"}, NO),
            (PART_TIME, NO),
            ({"citizenship": "eu_eea_swiss"}, FITS),
            ({"fee_status": "international"}, FITS),  # still an Irish citizen
            # "Irish / EU students only", which doesn't settle who else pays the EU fee rate.
            ({"citizenship": "uk"}, CHECK),
            ({"citizenship": "other"}, CHECK),
            # "Applications received from Non EU / International students will not be considered."
            ({"citizenship": "uk", "fee_status": "international"}, NO),
            ({"citizenship": "other", "fee_status": "international"}, NO),
        ],
    ),
    "sch-roi-mu-languages 2026-27 student": (
        MASTERS,
        [
            *ELSEWHERE,
            ({"study_level": "undergraduate"}, NO),
            (PART_TIME, NO),
            ({"fee_status": "international"}, FITS),  # two are kept for them
        ],
    ),
    "sch-roi-mu-mba 2026-27 student": (
        MASTERS,
        [
            *ELSEWHERE,
            ({"study_level": "undergraduate"}, NO),
            ({"fee_status": "international"}, FITS),  # "open to both EU and non-EU applicants"
        ],
    ),
    "sch-roi-mu-30club 2026-27 student": (
        MASTERS,
        # Maynooth doesn't say it's only for women, though the 30% Club does. So it's a check.
        [*ELSEWHERE, ({"study_level": "undergraduate"}, NO), ({"is_woman": False}, FITS)],
    ),
    "sch-roi-mu-economics 2026-27 student": (
        MASTERS,
        [
            *ELSEWHERE,
            ({"study_level": "undergraduate"}, NO),
            (PART_TIME, FITS),  # in second year
            ({"citizenship": "other", "fee_status": "international"}, FITS),
        ],
    ),
}
