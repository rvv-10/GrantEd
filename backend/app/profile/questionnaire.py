"""How the questions are put to a student: their order, topics, and the words for each choice.

`fields.py` says what a rule may use. This file is only wording and order, so it can't change a
result. The first topic comes first because its answers rule out the most other questions.
"""

from app.profile.fields import FIELDS

TOPICS: dict[str, tuple[str, ...]] = {
    "The basics": (
        "college",
        "study_jurisdiction",
        "study_level",
        "study_mode",
        "ordinary_residence",
        "citizenship",
        "residence_last_5_years",
    ),
    "Your course": (
        "study_area",
        "course_qualification",
        "course_nfq_level",
        "course_length_years",
        "is_first_year",
        "is_repeating",
        "studies_by_distance_learning",
        "course_on_susi_approved_list",
        "fee_status",
        "course_on_revenue_approved_list",
    ),
    "About you": (
        "lived_in_uk_ci_iom_3_years_before_course",
        "lived_in_uk_eea_ch_3_years_before_course",
        "uk_immigration_status",
        "highest_qualification",
        "course_above_highest_award",
        "first_time_in_higher_education",
        "age_at_course_start",
        "age_on_1_january_of_entry_year",
        "age_at_start_of_first_course_tax_year",
        "is_woman",
        "has_disability_affecting_study",
    ),
    "Your household": (
        # Children and other students come before income, because they raise the income limits.
        "dependent_children",
        "other_household_students",
        "household_income_eur",
        "household_income_gbp",
        "household_long_term_welfare_payment",
        "receives_btea_or_vtos",
        "assessed_by_uk_funding_body",
    ),
    "Your rent": (
        "rent_payer",
        "rental_property_in_state",
        "rental_is_sole_residence",
        "rental_is_term_time_residence",
        "landlord_relationship",
        "landlord_is_housing_body",
        "receives_state_housing_support",
    ),
    "Tax and fees": (
        "student_has_income_tax_liability",
        "parent_has_income_tax_liability",
        "student_tuition_fees_eur",
        "parent_tuition_fees_eur",
    ),
}
TOPIC_OF = {name: topic for topic, names in TOPICS.items() for name in names}
ORDER = tuple(TOPIC_OF)

# A student may want to skip these for a reason other than not knowing.
SENSITIVE = frozenset(
    {
        "citizenship",
        "uk_immigration_status",
        "is_woman",
        "has_disability_affecting_study",
        "household_income_eur",
        "household_income_gbp",
        "household_long_term_welfare_payment",
        "receives_btea_or_vtos",
        "receives_state_housing_support",
    }
)

# Health data. The law asks for explicit consent before any use of these (GDPR Article 9(2)(a)), so
# the website asks for it beside the question, and the API refuses the answer without it.
NEEDS_CONSENT = frozenset({"has_disability_affecting_study"})

_PLACES = {
    "ROI": "Republic of Ireland",
    "NI": "Northern Ireland",
    "GB": "England, Scotland or Wales",
    "other": "Somewhere else",
}
LABELS: dict[str, dict[str, str]] = {
    "college": {
        "dcu": "Dublin City University (DCU)",
        "maynooth": "Maynooth University",
        "qub": "Queen's University Belfast",
        "tcd": "Trinity College Dublin (TCD)",
        "tudublin": "Technological University Dublin (TU Dublin)",
        "ucd": "University College Dublin (UCD)",
        "other": "Another college or university",
    },
    "study_jurisdiction": _PLACES,
    "ordinary_residence": _PLACES,
    "study_level": {"undergraduate": "Undergraduate", "postgraduate": "Postgraduate"},
    "study_mode": {"full_time": "Full-time", "part_time": "Part-time"},
    "citizenship": {
        "irish": "Irish",
        "uk": "UK",
        "eu_eea_swiss": "Another EU or EEA country, or Switzerland",
        "other": "Another country",
    },
    "residence_last_5_years": {
        "roi": "The Republic of Ireland",
        "uk_eu_eea_swiss": "The UK, the EU, the EEA or Switzerland, adding them together",
        "other": "Neither of these",
    },
    "course_qualification": {
        "first_degree": "A degree, such as a BA or BSc",
        "foundation_degree": "A foundation degree",
        "cert_he": "A Certificate of Higher Education (CertHE)",
        "dip_he": "A Diploma of Higher Education (DipHE)",
        "hnc": "A Higher National Certificate (HNC)",
        "hnd": "A Higher National Diploma (HND)",
        "pgce_or_ite": "A PGCE, or another teacher-training qualification",
        "graduate_entry_medicine": "Graduate-entry medicine",
        "other": "Something else",
    },
    "study_area": {
        "arts": "Arts, humanities or languages",
        "business": "Business, economics or finance",
        "computing": "Computing or data",
        "creative": "Art, design, music, drama or media",
        "education": "Teaching or education",
        "engineering": "Engineering, architecture or construction",
        "health": "Medicine, nursing or another health subject",
        "hospitality": "Hospitality, tourism or food",
        "law": "Law or criminology",
        "science": "Science or maths",
        "social": "Social sciences, such as psychology or politics",
    },
    "fee_status": {
        "free_fees": "None: the State pays my tuition fees",
        "eu": "EU fees",
        "international": "International (non-EU) fees",
    },
    "uk_immigration_status": {
        "settled": "Settled status",
        "pre_settled": "Pre-settled status",
        "other": "Another kind of permission to live there",
        "none": "No",
    },
    "highest_qualification": {
        "none_from_college": "None",
        "below_degree": "One below a degree, such as a Higher Certificate or HND",
        "ordinary_degree": "An ordinary degree",
        "honours_degree": "An honours degree",
        "postgraduate": "A postgraduate qualification",
    },
    "rent_payer": {
        "student": "I do",
        "parent": "My parent",
        "other": "Someone else",
        "nobody": "Nobody. I don't rent",
    },
    "landlord_relationship": {
        "none": "No",
        "parent": "Yes, my parent",
        "other_relative": "Yes, another relative of mine or my parent's",
    },
}


def words(name: str) -> tuple[str, str]:
    """The question and, after its question mark, any help with answering it."""
    question, _, hint = (FIELDS[name].question or "").partition("?")
    return f"{question}?", hint.strip()
