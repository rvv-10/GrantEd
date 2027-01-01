"""Made-up students for every recorded rule, with the result each one should get.

The expected results come from reading the official quotes in the records, not from running the
engine. For each rule there's one student who fits, then the same student with something changed.

The last test shows the examples are complete. It gets each requirement slightly wrong, one at a
time, and expects a student's result to change. So a new condition needs its own example.
"""

from collections.abc import Iterator
from copy import deepcopy
from datetime import date

import pytest

from app.eligibility.evaluate import Evaluation, Profile, evaluate
from app.eligibility.operators import Money
from app.eligibility.rules import parse_rule
from app.eligibility.truth import Truth
from tests.unit.eligibility import (
    examples_dcu,
    examples_maynooth,
    examples_nui,
    examples_subjects,
    examples_trinity,
    examples_tudublin,
)
from tests.unit.eligibility.students import (
    ASKS,
    AT_QUEENS,
    AT_UCD,
    CHECK,
    DEGREES,
    DIPLOMAS,
    EXCEPTION,
    FITS,
    NO,
    PART_TIME,
    POSTGRADUATE,
    PRIVATE,
    UNDERGRADUATE,
    Examples,
    each,
    euro,
    income,
    income_limits,
    pounds,
)
from tests.unit.eligibility.test_real_rules import RULES

AS_OF = date(2026, 12, 29)

FROM_THE_REPUBLIC = {
    "citizenship": "irish",
    "ordinary_residence": "ROI",
    "lived_in_uk_ci_iom_3_years_before_course": False,
}
EU_PRE_SETTLED = {"citizenship": "eu_eea_swiss", "uk_immigration_status": "pre_settled"}

# Student Finance NI asks the same things about citizenship and residence for four schemes.
SFNI_RESIDENCE = [
    ({"citizenship": "irish"}, FITS),
    ({"citizenship": "other"}, EXCEPTION),
    ({"citizenship": "other", "uk_immigration_status": "settled"}, FITS),
    ({"ordinary_residence": "ROI"}, EXCEPTION),
    ({"lived_in_uk_ci_iom_3_years_before_course": False}, EXCEPTION),
]
SFNI_EU_CITIZEN = [
    ({"citizenship": "eu_eea_swiss", "uk_immigration_status": "pre_settled"}, FITS),
    ({"citizenship": "eu_eea_swiss", "uk_immigration_status": "none"}, EXCEPTION),
]
SUSI = [
    (POSTGRADUATE, NO),
    (PART_TIME, NO),
    ({"course_on_susi_approved_list": False}, EXCEPTION),
    ({"citizenship": "other"}, EXCEPTION),
    ({"residence_last_5_years": "other"}, NO),
    ({"course_above_highest_award": False}, EXCEPTION),
    ({"is_repeating": True}, EXCEPTION),
    *each("citizenship", "uk", "eu_eea_swiss", gives=FITS),
    # SUSI has to look at earlier study and time limits, but none of these is a no.
    ({"is_first_year": False}, CHECK),
    ({"first_time_in_higher_education": False}, CHECK),
    ({"course_nfq_level": 7}, FITS),
    ({"course_nfq_level": 6}, CHECK),
]

# The postgraduate grants: a one-year master's after an honours degree.
SUSI_POSTGRADUATE = [
    (UNDERGRADUATE, NO),
    (PART_TIME, NO),
    ({"course_length_years": 0}, NO),
    ({"course_on_susi_approved_list": False}, NO),
    ({"course_nfq_level": 7}, NO),
    ({"study_jurisdiction": "NI"}, FITS),  # Queen's, Ulster, St Mary's or Stranmillis
    ({"study_jurisdiction": "NI", "course_nfq_level": 7}, FITS),  # no NFQ levels there
    ({"study_jurisdiction": "GB"}, NO),
    ({"citizenship": "other"}, EXCEPTION),
    ({"residence_last_5_years": "other"}, NO),
    *each("citizenship", "uk", "eu_eea_swiss", gives=FITS),
    ({"is_repeating": True}, EXCEPTION),
    ({"course_above_highest_award": False}, EXCEPTION),
    # A Higher Diploma is level 8, like the degree they have. SUSI approves it, so it isn't a no.
    ({"course_above_highest_award": False, "course_nfq_level": 8}, CHECK),
]

RENTING = {
    "rental_property_in_state": True,
    "landlord_relationship": "none",
    "landlord_is_housing_body": False,
    "receives_state_housing_support": False,
    "course_on_revenue_approved_list": True,
}
RENT_STUDENT = (
    RENTING
    | {
        "rent_payer": "student",
        "rental_is_sole_residence": True,
        "student_has_income_tax_liability": True,
    },
    [
        ({"rent_payer": "parent"}, NO),
        ({"rental_property_in_state": False}, NO),
        ({"receives_state_housing_support": True}, NO),
        ({"landlord_is_housing_body": True}, NO),
        ({"rental_is_sole_residence": False}, FITS),
        (
            {"rental_is_sole_residence": False, "course_on_revenue_approved_list": False},
            EXCEPTION,  # a second home near work can count
        ),
        ({"landlord_relationship": "parent"}, NO),
        ({"landlord_relationship": "other_relative"}, CHECK),
        ({"student_has_income_tax_liability": False}, NO),
    ],
)
RENT_PARENT = (
    RENTING
    | {
        "rent_payer": "parent",
        "rental_is_term_time_residence": True,
        "age_at_start_of_first_course_tax_year": 22,
        "parent_has_income_tax_liability": True,
    },
    [
        ({"rent_payer": "student"}, NO),
        ({"rental_property_in_state": False}, NO),
        ({"rental_is_term_time_residence": False}, NO),
        ({"course_on_revenue_approved_list": False}, NO),
        ({"receives_state_housing_support": True}, EXCEPTION),
        ({"landlord_is_housing_body": True}, NO),
        ({"landlord_relationship": "parent"}, NO),
        ({"landlord_relationship": "other_relative"}, EXCEPTION),
        ({"age_at_start_of_first_course_tax_year": 23}, NO),
        ({"parent_has_income_tax_liability": False}, NO),
    ],
)


def fee_relief(who: str) -> tuple[Profile, list]:
    """The fees must be more than €2,350 full-time, or €1,175 part-time, in the tax year."""
    fees, tax = f"{who}_tuition_fees_eur", f"{who}_has_income_tax_liability"
    student = AT_UCD | {"course_on_revenue_approved_list": False, fees: euro(2_351), tax: True}
    return student, [
        ({fees: euro(2_350)}, NO),
        ({fees: Money(2_000, 3_000)}, ASKS),
        (PART_TIME | {fees: euro(1_176)}, CHECK),
        (PART_TIME | {fees: euro(1_175)}, NO),
        (PRIVATE | {"course_on_revenue_approved_list": True}, FITS),
        (PRIVATE, EXCEPTION),
        *each("study_jurisdiction", "NI", "GB", gives=FITS),
        ({"study_jurisdiction": "other"}, EXCEPTION),
        ({"course_on_revenue_approved_list": True}, FITS),
        ({"course_length_years": 2}, FITS),
        ({"course_length_years": 1}, NO),
        (POSTGRADUATE, CHECK),
        (POSTGRADUATE | {"highest_qualification": "ordinary_degree"}, CHECK),
        (POSTGRADUATE | {"highest_qualification": "postgraduate"}, CHECK),
        (POSTGRADUATE | {"course_length_years": 0}, NO),
        (POSTGRADUATE | {"course_length_years": 4}, CHECK),
        (POSTGRADUATE | {"course_length_years": 5}, NO),
        (POSTGRADUATE | {"highest_qualification": "below_degree"}, EXCEPTION),
        ({tax: False}, NO),
    ]


# The student who fits, then what changes and the result it should give.
EXAMPLES: Examples = {
    "sch-roi-rtc 2026 student": RENT_STUDENT,
    "sch-roi-rtc 2027 student": RENT_STUDENT,
    "sch-roi-rtc 2026 parent": RENT_PARENT,
    "sch-roi-rtc 2027 parent": RENT_PARENT,
    "sch-roi-tfr 2026 student": fee_relief("student"),
    "sch-roi-tfr 2026 parent": fee_relief("parent"),
    "sch-roi-tfr 2027 student": fee_relief("student"),
    "sch-roi-tfr 2027 parent": fee_relief("parent"),
    "sch-roi-susi-fee 2026-27 student": (
        AT_UCD,
        [
            *SUSI,
            ({"study_jurisdiction": "NI"}, NO),
            ({"residence_last_5_years": "uk_eu_eea_swiss"}, FITS),
            # "Reckonable income must be under" these, and €4,950 more for each other student.
            *income_limits({(0, 3): 120_000, (4, 7): 131_520, (8, 20): 142_570}, per_student=4_950),
            ({"household_income_eur": Money(110_000, 130_000)}, ASKS),
        ],
    ),
    "sch-roi-susi-pg 2026-27 student": (
        AT_UCD | POSTGRADUATE,
        [
            *SUSI_POSTGRADUATE,
            ({"residence_last_5_years": "uk_eu_eea_swiss"}, FITS),
            # "Reckonable income must be under" these, and €4,950 more for each other student.
            *income_limits({(0, 3): 64_315, (4, 7): 70_490, (8, 20): 76_410}, per_student=4_950),
        ],
    ),
    "sch-roi-susi-pg-maint 2026-27 student": (
        AT_UCD | POSTGRADUATE,
        [
            *SUSI_POSTGRADUATE,
            ({"residence_last_5_years": "uk_eu_eea_swiss"}, NO),  # the fee grant only
            ({"receives_btea_or_vtos": True}, NO),
            # "Reckonable income must be under" these, and €4,785 more for each other student.
            *income_limits({(0, 3): 58_470, (4, 7): 64_080, (8, 20): 69_465}, per_student=4_785),
        ],
    ),
    "sch-roi-susi-maint 2026-27 student": (
        AT_UCD,
        [
            *SUSI,
            ({"residence_last_5_years": "uk_eu_eea_swiss"}, NO),  # the fee grant only
            ({"receives_btea_or_vtos": True}, NO),
            # A public college in the UK counts, for a course of at least 2 years.
            ({"course_on_susi_approved_list": False, "study_jurisdiction": "NI"}, FITS),
            ({"course_on_susi_approved_list": False, "study_jurisdiction": "GB"}, FITS),
            (
                {
                    "course_on_susi_approved_list": False,
                    "study_jurisdiction": "NI",
                    "course_length_years": 2,
                },
                FITS,
            ),
            (
                {"course_on_susi_approved_list": False, "study_jurisdiction": "NI"} | PRIVATE,
                EXCEPTION,
            ),
            (
                {
                    "course_on_susi_approved_list": False,
                    "study_jurisdiction": "NI",
                    "course_length_years": 1,
                },
                EXCEPTION,
            ),
            # "Reckonable income must be under" these, and €4,785 more for each other student.
            *income_limits({(0, 3): 58_470, (4, 7): 64_080, (8, 20): 69_465}, per_student=4_785),
        ],
    ),
    "sch-roi-saa 2026-27 student": (
        AT_UCD | {"receives_state_housing_support": False},
        [
            *each("college", "dcu", "maynooth", "tcd", "tudublin", gives=FITS),
            ({"college": "other"}, CHECK),  # is it on the list?
            ({"college": "qub", "study_jurisdiction": "NI"}, NO),
            ({"ordinary_residence": "NI"}, CHECK),  # the rules say "Ireland"
            *each("ordinary_residence", "GB", "other", gives=NO),
            ({"course_length_years": 1}, FITS),
            ({"course_length_years": 0}, NO),
            ({"course_nfq_level": 6}, FITS),
            ({"course_nfq_level": 5}, NO),
            ({"fee_status": "international"}, NO),
            ({"fee_status": "eu"}, FITS),
            ({"receives_state_housing_support": True}, NO),
            (PART_TIME, FITS),
            (POSTGRADUATE, FITS),
        ],
    ),
    "sch-roi-uversity 2027-28 student": (
        AT_UCD | {"age_on_1_january_of_entry_year": 23},
        [
            ({"study_jurisdiction": "NI", "residence_last_5_years": "uk_eu_eea_swiss"}, CHECK),
            ({"study_jurisdiction": "NI"}, FITS),
            ({"study_jurisdiction": "GB"}, NO),
            (POSTGRADUATE, NO),
            (PART_TIME, FITS),
            ({"course_qualification": "foundation_degree"}, NO),
            ({"highest_qualification": "below_degree"}, FITS),
            *each("highest_qualification", *DEGREES, gives=NO),
            ({"is_first_year": False}, NO),
            ({"age_on_1_january_of_entry_year": 22}, NO),
            *each("citizenship", "uk", "eu_eea_swiss", gives=FITS),
            ({"citizenship": "other"}, EXCEPTION),
        ],
    ),
    "sch-roi-1916 2026-27 student": (
        AT_UCD | {"household_long_term_welfare_payment": True},
        [
            ({"college_in_1916": False}, NO),
            (POSTGRADUATE, NO),
            ({"course_nfq_level": 6}, FITS),
            ({"course_nfq_level": 5}, NO),
            ({"course_nfq_level": 9}, NO),
            ({"course_length_years": 2}, FITS),
            ({"course_length_years": 1}, NO),
            ({"first_time_in_higher_education": False}, EXCEPTION),
            ({"residence_last_5_years": "uk_eu_eea_swiss"}, NO),
            ({"household_long_term_welfare_payment": False}, EXCEPTION),
            # "Reckonable income must be under" these, and €4,950 more for each other student.
            *income_limits({(0, 3): 28_600, (4, 7): 31_350, (8, 20): 33_980}, per_student=4_950),
        ],
    ),
    "sch-roi-saf 2026-27 student": (
        AT_UCD,
        [
            ({"college_in_saf": False}, NO),
            ({"course_length_years": 1}, FITS),
            ({"course_length_years": 0}, NO),
            ({"course_nfq_level": 6}, FITS),
            ({"course_nfq_level": 5}, NO),
            ({"fee_status": "eu"}, FITS),
            ({"fee_status": "international"}, NO),
            ({"course_above_highest_award": False}, EXCEPTION),
            (POSTGRADUATE, CHECK),  # the 4-year limit for PhD students
        ],
    ),
    "sch-roi-fsd 2026-27 student": (
        AT_UCD | {"has_disability_affecting_study": True},
        [
            ({"has_disability_affecting_study": False}, NO),
            ({"residence_last_5_years": "uk_eu_eea_swiss"}, NO),
            ({"citizenship": "other"}, EXCEPTION),
            *each("citizenship", "uk", "eu_eea_swiss", gives=FITS),
            ({"college_in_fsd": False}, NO),
            ({"course_nfq_level": 6}, FITS),
            ({"course_nfq_level": 5}, NO),
            ({"course_length_years": 2}, FITS),
            ({"course_length_years": 1}, NO),
            (PART_TIME | {"course_length_years": 1}, FITS),
            (PART_TIME | {"course_length_years": 0}, NO),
            (POSTGRADUATE, FITS),
            (POSTGRADUATE | {"course_length_years": 0}, NO),
            # In the UK it's for full-time courses at public colleges, and a postgraduate course
            # counts only in Northern Ireland.
            (AT_QUEENS | {"college_in_fsd": False, "course_length_years": 2}, CHECK),
            (AT_QUEENS | {"college_in_fsd": False, "course_length_years": 1}, NO),
            (AT_QUEENS | {"college_in_fsd": False} | PRIVATE, NO),
            (AT_QUEENS | {"college_in_fsd": False} | PART_TIME, NO),
            (AT_QUEENS | {"college_in_fsd": False} | POSTGRADUATE, CHECK),
            (AT_QUEENS | {"college_in_fsd": False} | POSTGRADUATE | {"course_length_years": 0}, NO),
            ({"college_in_fsd": False, "study_jurisdiction": "GB"}, CHECK),
            ({"college_in_fsd": False, "study_jurisdiction": "GB"} | POSTGRADUATE, NO),
            ({"college_in_fsd": False, "study_jurisdiction": "other"}, EXCEPTION),
        ],
    ),
    "sch-roi-ucd-cnf 2026-27 student": (
        AT_UCD,
        [
            ({"college": "qub"}, NO),
            ({"is_first_year": False}, NO),
            (POSTGRADUATE, NO),
            (PART_TIME, NO),
            (income(58_469), FITS),  # less than €58,470
            (income(58_470), NO),
            ({"residence_last_5_years": "uk_eu_eea_swiss"}, FITS),
            ({"residence_last_5_years": "other"}, NO),
            ({"fee_status": "eu"}, FITS),
            ({"fee_status": "international"}, NO),
        ],
    ),
    "sch-roi-ucd-thinkagain 2026-27 student": (
        AT_UCD | {"is_woman": True, "age_on_1_january_of_entry_year": 23},
        [
            ({"college": "other"}, NO),
            (POSTGRADUATE, NO),
            (PART_TIME, FITS),
            ({"is_woman": False}, NO),
            ({"age_on_1_january_of_entry_year": 22}, EXCEPTION),
            ({"highest_qualification": "below_degree"}, FITS),
            ({"highest_qualification": "ordinary_degree"}, NO),
            ({"first_time_in_higher_education": False}, EXCEPTION),
            ({"residence_last_5_years": "uk_eu_eea_swiss"}, FITS),
            ({"residence_last_5_years": "other"}, NO),
            ({"is_first_year": False}, CHECK),  # UCD checks that they're progressing
            ({"is_repeating": True}, CHECK),
            # Up to and including these, and €4,785 more for each other student.
            *income_limits(
                {(0, 3): 50_840, (4, 8): 55_768, (9, 20): 60_445}, per_student=4_785, included=True
            ),
        ],
    ),
    "sch-ni-scl 2026-27 student": (
        AT_QUEENS | {"college": "ucd", "study_jurisdiction": "ROI"},
        [
            *SFNI_RESIDENCE,
            ({"study_jurisdiction": "NI"}, NO),
            (POSTGRADUATE, NO),
            (PART_TIME, NO),
            *each("course_qualification", *DIPLOMAS, gives=FITS),
            *each("course_qualification", "pgce_or_ite", "other", gives=NO),
            (PRIVATE, EXCEPTION),
            ({"highest_qualification": "ordinary_degree"}, FITS),
            *each("highest_qualification", "honours_degree", "postgraduate", gives=EXCEPTION),
        ],
    ),
    "sch-ni-tfl 2026-27 student": (
        AT_QUEENS,
        [
            *SFNI_RESIDENCE,
            *SFNI_EU_CITIZEN,
            (FROM_THE_REPUBLIC, EXCEPTION),  # the loan for fees only is theirs
            ({"citizenship": "other", "uk_immigration_status": "pre_settled"}, EXCEPTION),
            ({"study_jurisdiction": "GB"}, FITS),
            ({"study_jurisdiction": "ROI"}, NO),  # that's the Student Contribution Loan
            (PART_TIME, NO),
            *each("course_qualification", *DIPLOMAS, "pgce_or_ite", gives=FITS),
            ({"course_qualification": "graduate_entry_medicine"}, FITS),
            ({"course_qualification": "other"}, NO),
            ({"highest_qualification": "below_degree"}, FITS),
            *each("highest_qualification", *DEGREES, gives=EXCEPTION),
        ],
    ),
    "sch-ni-tfl-fees 2026-27 student": (
        AT_QUEENS | FROM_THE_REPUBLIC | {"lived_in_uk_eea_ch_3_years_before_course": True},
        [
            ({"citizenship": "uk"}, EXCEPTION),
            (EU_PRE_SETTLED, FITS),
            (EU_PRE_SETTLED | {"uk_immigration_status": "none"}, EXCEPTION),
            ({"citizenship": "other", "uk_immigration_status": "pre_settled"}, EXCEPTION),
            ({"lived_in_uk_eea_ch_3_years_before_course": False}, EXCEPTION),
            *each("study_jurisdiction", "GB", "ROI", gives=NO),
            (PART_TIME, NO),
            *each("course_qualification", *DIPLOMAS, "pgce_or_ite", gives=FITS),
            *each("course_qualification", "graduate_entry_medicine", "other", gives=NO),
            *each("highest_qualification", "below_degree", *DEGREES, gives=CHECK),
            # Missing either one leaves this form. With both, it's the online application.
            ({"ordinary_residence": "NI"}, FITS),
            ({"lived_in_uk_ci_iom_3_years_before_course": True}, FITS),
            (
                {"ordinary_residence": "NI", "lived_in_uk_ci_iom_3_years_before_course": True},
                NO,
            ),
        ],
    ),
    "sch-ni-maint 2026-27 student": (
        AT_QUEENS,
        [
            *SFNI_RESIDENCE,
            *SFNI_EU_CITIZEN,
            (PART_TIME, NO),
            *each("course_qualification", *DIPLOMAS, "pgce_or_ite", gives=FITS),
            ({"course_qualification": "graduate_entry_medicine"}, NO),
            *each("study_jurisdiction", "ROI", "GB", gives=FITS),
            ({"study_jurisdiction": "other"}, NO),
            # A private college can count only in the UK.
            (PRIVATE, EXCEPTION),
            (PRIVATE | {"study_jurisdiction": "GB"}, EXCEPTION),
            (PRIVATE | {"study_jurisdiction": "ROI"}, NO),
            *each("highest_qualification", *DEGREES, gives=EXCEPTION),
            # The loan is for under 60s. From 60 there's a grant, up to and including £41,065.
            ({"age_at_course_start": 59, "household_income_gbp": pounds(90_000)}, FITS),
            ({"age_at_course_start": 60, "household_income_gbp": pounds(41_065)}, FITS),
            ({"age_at_course_start": 60, "household_income_gbp": pounds(41_066)}, NO),
            ({"age_at_course_start": 60, "household_income_gbp": Money(40_000, 50_000)}, ASKS),
        ],
    ),
    "sch-ni-dsa 2026-27 student": (
        AT_QUEENS | {"has_disability_affecting_study": True},
        [
            *SFNI_RESIDENCE,
            *SFNI_EU_CITIZEN,
            ({"has_disability_affecting_study": False}, NO),
            *each("study_jurisdiction", "ROI", "GB", gives=FITS),
            ({"study_jurisdiction": "other"}, NO),
            (PRIVATE, EXCEPTION),
            (PRIVATE | {"study_jurisdiction": "GB"}, EXCEPTION),
            (PRIVATE | {"study_jurisdiction": "ROI"}, NO),
            *each("course_qualification", *DIPLOMAS, "pgce_or_ite", gives=FITS),
            ({"course_qualification": "other"}, NO),
            (PART_TIME, FITS),
            (PART_TIME | {"study_jurisdiction": "GB"}, FITS),
            *((PART_TIME | {"course_qualification": diploma}, FITS) for diploma in DIPLOMAS),
            (PART_TIME | {"study_jurisdiction": "ROI"}, NO),
            (PART_TIME | {"course_qualification": "pgce_or_ite"}, NO),
            (POSTGRADUATE | {"course_qualification": "other"}, CHECK),
            (
                POSTGRADUATE | {"course_qualification": "other", "study_jurisdiction": "GB"},
                CHECK,
            ),
            (
                POSTGRADUATE | {"course_qualification": "other", "study_jurisdiction": "ROI"},
                EXCEPTION,  # only some colleges in the Republic
            ),
        ],
    ),
    "sch-ni-qub-bursary 2026-27 student": (
        AT_QUEENS,
        [
            ({"college": "ucd"}, NO),
            (PART_TIME, NO),
            (POSTGRADUATE, NO),
            (POSTGRADUATE | {"course_qualification": "pgce_or_ite"}, FITS),
            ({"ordinary_residence": "GB"}, FITS),
            ({"ordinary_residence": "ROI"}, EXCEPTION),
            ({"ordinary_residence": "other"}, NO),
            ({"household_income_gbp": pounds(19_203)}, FITS),  # up to and including £19,203
            ({"household_income_gbp": pounds(19_204)}, NO),
        ],
    ),
    "sch-ni-qub-ufaf 2026-27 student": (
        AT_QUEENS
        | {
            "ordinary_residence": "ROI",
            "studies_by_distance_learning": False,
            "assessed_by_uk_funding_body": True,
        },
        [
            ({"college": "other"}, NO),
            ({"ordinary_residence": "other"}, FITS),
            ({"ordinary_residence": "NI"}, NO),
            ({"ordinary_residence": "NI", "assessed_by_uk_funding_body": False}, FITS),
            ({"studies_by_distance_learning": True}, NO),
        ],
    ),
}


for college in (examples_dcu, examples_maynooth, examples_nui, examples_trinity, examples_tudublin):
    EXAMPLES |= college.EXAMPLES
EXAMPLES = examples_subjects.with_subjects(EXAMPLES)


def judge(name: str, change: Profile) -> Evaluation:
    return evaluate(EXAMPLES[name][0] | change, parse_rule(RULES[name]), AS_OF)


def outcome(name: str, change: Profile) -> str:
    found, usual = judge(name, change), judge(name, {})
    if found.result is Truth.FALSE:
        return NO
    if found.unanswered:
        return ASKS
    if found.needs_exception:
        return EXCEPTION
    if checks(usual) - checks(found):
        return "fits, with one check less"  # so the usual student wasn't the simplest one
    return CHECK if checks(found) - checks(usual) else FITS


def checks(found: Evaluation) -> set[str]:
    return {check.id for check in found.manual_checks if check.kind == "check"}


def students_with_the_wrong_result(name: str) -> Iterator[str]:
    for change, expected in [({}, FITS), *EXAMPLES[name][1]]:
        if (got := outcome(name, change)) != expected:
            yield f"{change}: expected {expected!r}, got {got!r}"


@pytest.mark.parametrize("name", RULES)
def test_each_student_gets_the_result_the_official_pages_give(name: str) -> None:
    assert list(students_with_the_wrong_result(name)) == []


# --- Do the examples notice a mistake? ----------------------------------------------------------

OPPOSITE = {
    "equals": "not_equals",
    "in": "not_in",
    "less_than": "greater_than_or_equal",
    "less_than_or_equal": "greater_than",
}
OPPOSITE |= {after: before for before, after in OPPOSITE.items()}

# From 59 instead of 60 changes nothing: someone who's 59 already fits as "under 60".
HARMLESS = {"sch-ni-maint 2026-27 student: aged_60_or_over with 59"}


def leaves(rule: dict) -> Iterator[tuple[str, dict]]:
    ((kind, body),) = rule.items()
    if kind in ("condition", "manual"):
        yield kind, body
    else:
        for child in body if isinstance(body, list) else [body]:
            yield from leaves(child)


def mistakes(kind: str, body: dict) -> Iterator[tuple[str, dict]]:
    """Ways to get one requirement slightly wrong: what to call it, and what to change."""
    if kind == "manual":
        yield "as the other kind", {"kind": "check" if body["kind"] == "exception" else "exception"}
        return
    value, increase = body["value"], body.get("increase")
    if increase:
        yield "with €1 more each", {"increase": {**increase, "amount": increase["amount"] + 1}}
    else:
        yield "reversed", {"operator": OPPOSITE[body["operator"]]}
    if type(value) is int:
        for wrong in (value - 1, value + 1):
            yield f"with {wrong}", {"value": wrong}
    if isinstance(value, list) and len(value) > 1:
        for left_out in value:
            yield f"without {left_out}", {"value": [v for v in value if v != left_out]}


@pytest.mark.parametrize("name", RULES)
def test_a_mistake_in_any_requirement_changes_a_students_result(
    name: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """So the examples above miss nothing, and a new condition can't be added without one."""
    unnoticed = []
    for position, (kind, body) in enumerate(leaves(RULES[name])):
        for label, change in mistakes(kind, body):
            broken = deepcopy(RULES[name])
            list(leaves(broken))[position][1].update(change)
            with monkeypatch.context() as patch:
                patch.setitem(RULES, name, broken)
                if not any(students_with_the_wrong_result(name)):  # stops at the first
                    unnoticed.append(f"{name}: {body['id']} {label}")
    assert set(unnoticed) <= HARMLESS
