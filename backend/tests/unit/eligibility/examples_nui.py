"""Made-up students for the National University of Ireland's grants (test_example_students.py)."""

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

AT_NUI = AT_UCD | {"has_disability_affecting_study": True}
# The regulations list every member. Cork, Galway and the rest are "other" here, so they check.
COLLEGES = [
    ({"college": "maynooth"}, FITS),
    ({"college": "other"}, CHECK),
    *each("college", "dcu", "tcd", "tudublin", "qub", gives=NO),
]

EXAMPLES: Examples = {
    # "have completed first year/stage one", on a degree at level 7 or 8, full-time or part-time
    "sch-roi-nui-donoghue 2026-27 student": (
        AT_NUI | {"is_first_year": False},
        [
            *COLLEGES,
            ({"is_first_year": True}, NO),
            ({"course_nfq_level": 7}, FITS),
            ({"course_nfq_level": 6}, NO),
            ({"study_level": "postgraduate"}, NO),
            ({"course_nfq_level": 9}, NO),
            (PART_TIME, FITS),
            ({"fee_status": "international"}, FITS),
        ],
    ),
    # "in the first year/stage of a primary degree programme"
    "sch-roi-nui-disability 2026-27 student": (
        AT_NUI,
        [
            *COLLEGES,
            ({"is_first_year": False}, NO),
            (POSTGRADUATE, NO),
            ({"has_disability_affecting_study": False}, NO),
        ],
    ),
}
