"""Every answer a rule may use: its type, its allowed values and the question that asks for it.

docs/fields.md explains the choices, and a test keeps the two the same. `misuse` tells the research
validator whether a rule's condition fits its field.
"""

# ruff: noqa: E501  (each question stays on one line, so it can be searched for)

from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from typing import Any, Literal

from app.eligibility.rules import ORDER

# The tax year that the questions ask about, and so the one that the results use. It's the last
# whole year: a student knows what they paid in it, and it's claimed back in the year after. Move
# it on when this year's fees have been paid, in the autumn.
TAX_YEAR = "2026"


@dataclass(frozen=True)
class ProfileField:
    name: str
    kind: Literal["enum", "boolean", "integer", "money"]
    question: str | None  # None: not asked, but looked up from the student's college
    choices: tuple[str, ...] = ()
    lowest: int = 0
    highest: int = 0


def choice(name: str, question: str, *choices: str) -> ProfileField:
    return ProfileField(name, "enum", question, choices=choices)


def yes_or_no(name: str, question: str) -> ProfileField:
    return ProfileField(name, "boolean", question)


def number(name: str, question: str, lowest: int, highest: int) -> ProfileField:
    return ProfileField(name, "integer", question, lowest=lowest, highest=highest)


def money(name: str, question: str) -> ProfileField:
    return ProfileField(name, "money", question)


def from_college(name: str) -> ProfileField:
    return ProfileField(name, "boolean", None)


_ALL = (
    choice(
        "study_jurisdiction", "Where is your college or university?", "ROI", "NI", "GB", "other"
    ),
    choice("study_level", "What level is your course?", "undergraduate", "postgraduate"),
    choice("study_mode", "Do you study full-time or part-time?", "full_time", "part_time"),
    choice(
        "course_qualification",
        "What will your course lead to?",
        "first_degree",
        "foundation_degree",
        "cert_he",
        "dip_he",
        "hnc",
        "hnd",
        "pgce_or_ite",
        "graduate_entry_medicine",
        "other",
    ),
    from_college("institution_publicly_funded"),
    choice(
        "ordinary_residence",
        "Where do you normally live, when you're not away studying?",
        "ROI",
        "NI",
        "GB",
        "other",
    ),
    yes_or_no(
        "lived_in_uk_ci_iom_3_years_before_course",
        "Did you live in the UK, the Channel Islands or the Isle of Man for the 3 years before your course started?",
    ),
    yes_or_no(
        "lived_in_uk_eea_ch_3_years_before_course",
        "Did you live in the UK, the EEA (which includes Ireland) or Switzerland for the 3 years before your course started?",
    ),
    choice("rent_payer", "Who pays your rent?", "student", "parent", "other", "nobody"),
    yes_or_no("rental_property_in_state", "Is the home you rent in the Republic of Ireland?"),
    yes_or_no("rental_is_sole_residence", "Is it the only home available to you?"),
    yes_or_no("rental_is_term_time_residence", "Is it where you live during term?"),
    choice(
        "landlord_relationship",
        "Is your landlord related to you or your family?",
        "none",
        "parent",
        "other_relative",
    ),
    yes_or_no(
        "landlord_is_housing_body",
        "Is your landlord a council, a housing association (Approved Housing Body), a Government Minister or the Office of Public Works? A university or college isn't one of these",
    ),
    yes_or_no(
        "receives_state_housing_support",
        "Is your rent supported by HAP, Rent Supplement or the Rental Accommodation Scheme?",
    ),
    yes_or_no(
        "course_on_revenue_approved_list",
        "Is your course on Revenue's approved list for tuition fee relief?",
    ),
    number(
        "age_at_start_of_first_course_tax_year",
        "How old were you on 1 January of the year you first started an approved course?",
        0,
        120,
    ),
    yes_or_no(
        "student_has_income_tax_liability",
        f"Did you, or will you, pay any Income Tax in Ireland for {TAX_YEAR}?",
    ),
    yes_or_no(
        "parent_has_income_tax_liability",
        "Does the parent who pays your rent or fees pay Income Tax in Ireland?",
    ),
    number("dependent_children", "How many dependent children are in your household?", 0, 20),
    number(
        "other_household_students",
        "How many other people in your household are in full-time college or further education (or an approved part-time course) this year?",
        0,
        20,
    ),
    money(
        "household_income_eur",
        "What was your household's total income before tax in 2025? Leave out Child Benefit. If you were 23 or over when you started college and live away from your parents, count your own income and your partner's. Otherwise, count your own and your parents' or guardians'. Schemes for 2026/27 look at 2025",
    ),
    choice(
        "citizenship",
        "What's your citizenship? If you have more than one, pick the first that applies",
        "irish",
        "uk",
        "eu_eea_swiss",
        "other",
    ),
    choice(
        "residence_last_5_years",
        "In the 5 years before your course, where did you live for at least 3 of them? Pick the first one that's true",
        "roi",
        "uk_eu_eea_swiss",
        "other",
    ),
    yes_or_no(
        "course_on_susi_approved_list", "Are your course and college on SUSI's approved list?"
    ),
    yes_or_no(
        "course_above_highest_award",
        "Will your course give you a higher qualification than any you already have?",
    ),
    yes_or_no("is_repeating", "Are you repeating any part of your course this year?"),
    choice(
        "uk_immigration_status",
        "Do you have settled or pre-settled status in the UK?",
        "settled",
        "pre_settled",
        "other",
        "none",
    ),
    choice(
        "highest_qualification",
        "What's the highest college or university qualification you already have?",
        "none_from_college",
        "below_degree",
        "ordinary_degree",
        "honours_degree",
        "postgraduate",
    ),
    number(
        "course_length_years",
        "How many years does your course last? Round down, so 18 months is 1",
        0,
        10,
    ),
    yes_or_no(
        "receives_btea_or_vtos",
        "Do you get the Back to Education Allowance (BTEA) or a VTOS payment?",
    ),
    money(
        "student_tuition_fees_eur",
        f"How much of your tuition fees and student contribution did you pay yourself in {TAX_YEAR}? Leave out levies and anything a grant, scholarship or employer paid, and count at most €7,000 a course",
    ),
    money(
        "parent_tuition_fees_eur",
        f"How much did your parent pay in tuition fees and student contributions in {TAX_YEAR}, for you and any other students? Leave out levies and anything a grant, scholarship or employer paid, and count at most €7,000 a course",
    ),
    number(
        "age_at_course_start",
        "How old were you on the first day of your course's first academic year?",
        0,
        120,
    ),
    money(
        "household_income_gbp",
        "What was your household's total income before tax in the 2024-25 tax year? Count your parents' income too, unless Student Finance NI classes you as an independent student. Then count your partner's. Schemes for 2026/27 look at 2024-25",
    ),
    yes_or_no(
        "has_disability_affecting_study",
        "Do you have a disability, long-term health condition, mental-health condition or learning difficulty that affects your studies? You can skip this",
    ),
    from_college("college_in_saf"),
    number(
        "course_nfq_level",
        "What level is your course on the National Framework of Qualifications (NFQ)? An honours degree is 8",
        1,
        10,
    ),
    choice(
        "fee_status",
        "What kind of tuition fees are you charged?",
        "free_fees",
        "eu",
        "international",
    ),
    from_college("college_in_1916"),
    yes_or_no(
        "first_time_in_higher_education",
        "Is your current course your first time in higher education?",
    ),
    yes_or_no(
        "household_long_term_welfare_payment",
        "Did you or anyone in your household get a long-term social welfare payment in 2025? Schemes for 2026/27 look at 2025",
    ),
    from_college("college_in_fsd"),
    choice(
        "college",
        "Which college or university are you at, or starting at?",
        "dcu",
        "maynooth",
        "qub",
        "tcd",
        "tudublin",
        "ucd",
        "other",
    ),
    yes_or_no("is_first_year", "Are you starting, or in, the first year of your course?"),
    yes_or_no("is_woman", "Do you identify as female? You can skip this"),
    number(
        "age_on_1_january_of_entry_year",
        "How old were you on 1 January of the year you started this course?",
        0,
        120,
    ),
    yes_or_no(
        "assessed_by_uk_funding_body",
        "Has a UK funding body, such as Student Finance NI, assessed you for student finance this year?",
    ),
    yes_or_no("studies_by_distance_learning", "Do you study by distance learning?"),
    choice(
        "study_area",
        "What do you study, or plan to study? If your course mixes two of these, or none fits, choose “Not sure” so you don't miss anything",
        "arts",
        "business",
        "computing",
        "creative",
        "education",
        "engineering",
        "health",
        "hospitality",
        "law",
        "science",
        "social",
    ),
)

FIELDS = {field.name: field for field in _ALL}
COLLEGE_FACTS = frozenset(name for name, field in FIELDS.items() if field.question is None)


def misuse(condition: Mapping[str, Any]) -> Iterator[str]:
    """What a condition gets wrong about its field. The rule models check everything else.

    A typo must fail in CI, not become UNKNOWN for every student (R5). This takes the condition as
    written in the file, so one run can report these mistakes and the models' together.
    """
    name, operator, value = (condition.get(key) for key in ("field", "operator", "value"))
    field = FIELDS.get(name) if isinstance(name, str) else None
    if field is None:
        yield f"field {name} isn't in docs/fields.md"
        return
    if operator in ORDER and field.kind not in ("integer", "money"):
        yield f"operator {operator} only works on numbers, and {name} is {field.kind}"
    if operator not in ORDER and field.kind == "money":
        yield f"{name} is a band of money, so it can't use {operator} (ADR 0009)"
    for item in value if isinstance(value, list) else [value]:
        if field.kind == "enum" and item not in field.choices:
            yield f"{item!r} isn't an allowed value of {name}"
        if field.kind == "boolean" and not isinstance(item, bool):
            yield f"{name} needs true or false, not {item!r}"
        if field.kind in ("integer", "money") and type(item) is not int:
            yield f"{name} needs a whole number, not {item!r}"
    increase = condition.get("increase")
    if increase is None:
        return
    if field.kind != "money":
        yield "increase only works on an upper limit for a money field"
    for_each = increase.get("for_each") if isinstance(increase, dict) else None
    if isinstance(for_each, str) and (for_each not in FIELDS or FIELDS[for_each].kind != "integer"):
        yield "increase for_each must be a whole-number field in docs/fields.md"
