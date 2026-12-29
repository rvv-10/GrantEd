"""Made-up students that the examples for every scheme start from, and the results they can get."""

from app.eligibility.evaluate import Profile
from app.eligibility.operators import Money

Examples = dict[str, tuple[Profile, list[tuple[Profile, str]]]]

FITS = "fits"  # nothing left to ask, and no exception needed
CHECK = "fits, with one more check"  # than the student who fits has: the provider has to look
NO = "no"
EXCEPTION = "needs an exception"  # no, unless the provider makes one
ASKS = "asks"  # another answer could still change it

euro = pounds = Money.exactly

UNDERGRADUATE = {
    "study_level": "undergraduate",
    "study_mode": "full_time",
    "course_qualification": "first_degree",
    "course_nfq_level": 8,
    "course_length_years": 3,
    "is_first_year": True,
    "is_repeating": False,
    "first_time_in_higher_education": True,
    "course_above_highest_award": True,
    "highest_qualification": "none_from_college",
}
AT_UCD = UNDERGRADUATE | {
    "college": "ucd",
    "study_jurisdiction": "ROI",
    "institution_publicly_funded": True,
    "college_in_saf": True,
    "college_in_1916": True,
    "college_in_fsd": True,
    "citizenship": "irish",
    "ordinary_residence": "ROI",
    "residence_last_5_years": "roi",
    "fee_status": "free_fees",
    "course_on_susi_approved_list": True,
    "receives_btea_or_vtos": False,
    "household_income_eur": euro(20_000),
    "dependent_children": 0,
    "other_household_students": 0,
}
AT_QUEENS = UNDERGRADUATE | {
    "college": "qub",
    "study_jurisdiction": "NI",
    "institution_publicly_funded": True,
    "citizenship": "uk",
    "uk_immigration_status": "none",
    "ordinary_residence": "NI",
    "lived_in_uk_ci_iom_3_years_before_course": True,
    "age_at_course_start": 18,
    "household_income_gbp": pounds(15_000),
}
PRIVATE = {"institution_publicly_funded": False}
PART_TIME = {"study_mode": "part_time"}
POSTGRADUATE = {
    "study_level": "postgraduate",
    "course_nfq_level": 9,
    "course_length_years": 1,
    "highest_qualification": "honours_degree",
}


def income(euros: int, children: int = 0, students: int = 0) -> Profile:
    return {
        "household_income_eur": euro(euros),
        "dependent_children": children,
        "other_household_students": students,
    }


def income_limits(
    limits: dict[tuple[int, int], int], *, per_student: int, included: bool = False
) -> list[tuple[Profile, str]]:
    """The highest income that fits, and one euro more, for the smallest and largest families.

    `limits` is the official limit for a family with this many children, from the fewest to the
    most. `included` says whether an income of exactly the limit still fits.
    """
    cases = []
    for (fewest, most), limit in limits.items():
        for children in (fewest, most):
            for students in (0, 1, 2):
                highest = limit + students * per_student - (0 if included else 1)
                cases.append((income(highest, children, students), FITS))
                cases.append((income(highest + 1, children, students), NO))
    return cases


def each(field: str, *values: str, gives: str) -> list[tuple[Profile, str]]:
    return [({field: value}, gives) for value in values]


DEGREES = ("ordinary_degree", "honours_degree", "postgraduate")
DIPLOMAS = ("foundation_degree", "cert_he", "dip_he", "hnc", "hnd")
