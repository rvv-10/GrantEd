"""The subject areas each award accepts, worked out from the courses its page names.

An area is accepted if a course on the page could sensibly come under it. The rest get a no.
`with_subjects` adds these to the made-up students of every award listed here.
"""

from tests.unit.eligibility.students import FITS, NO, Examples, each

AREAS = (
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
)
# DCU Business School also teaches work psychology and business analytics.
AT_DCU_BUSINESS_SCHOOL = ("business", "computing", "social")
ELECTRONICS_AND_COMPUTING = ("engineering", "computing")
QUANTITY_SURVEYING = ("engineering", "business")

ACCEPTED: dict[str, tuple[str, ...]] = {
    "dcu-30club-bus": AT_DCU_BUSINESS_SCHOOL,
    "dcu-excel": AT_DCU_BUSINESS_SCHOOL,
    "dcu-gpa": AT_DCU_BUSINESS_SCHOOL,
    "dcu-thompson": ("business", "computing", "creative"),  # digital marketing
    "dcu-30club-fec": ELECTRONICS_AND_COMPUTING,
    "dcu-fidelity": ("computing", "business", "science"),  # "Computing for Business, Data Science"
    "mu-30club": ("business", "creative", "engineering"),  # one course is Design Innovation
    "mu-alg": ("law",),
    "mu-matheson": ("law",),
    "mu-foran": ("law",),
    "mu-tracey": ("law",),
    "mu-law-pg": ("law", "social"),  # one course is Comparative Criminology
    "mu-barrett": ELECTRONICS_AND_COMPUTING,  # one course is robotics
    "mu-endress": ELECTRONICS_AND_COMPUTING,
    "mu-economics": ("business", "social"),
    "mu-exile-pme": ("education",),
    # "STEM, Business and Design Innovation courses", which includes biomedical science
    "mu-glenveagh": ("science", "computing", "engineering", "health", "business", "creative"),
    "mu-languages": ("arts", "education", "social"),  # teaching English, and linguistics
    "mu-mba": ("business",),
    "mu-mulligan": ("law", "creative", "education"),  # law, music and teaching
    "mu-music-entrance": ("creative",),
    "mu-music-second": ("creative", "arts"),  # MH101 is an arts degree
    "mu-oconnor": ("science", "health"),
    "tcd-begley": ("health",),
    "tcd-bigger": ("health",),
    "tcd-temple": ("health",),
    "tcd-boland-budd": ("arts",),
    "tcd-skeffington": ("arts",),
    "tcd-clancy": ("arts",),
    "tcd-loyola": ("arts",),
    "tcd-religion": ("arts",),
    "tcd-ise": ("arts", "social"),  # peace studies and theology
    "tcd-e3": ("engineering", "computing", "science", "social"),  # Natural Sciences has geography
    "tcd-economics": ("business", "social"),
    # These three name what's left out. Economics isn't in Trinity's business school, and an arts
    # master's can be in digital humanities, so business and computing aren't always a no.
    "tcd-european": tuple(area for area in AREAS if area not in ELECTRONICS_AND_COMPUTING),
    "tcd-maxwell": tuple(a for a in AREAS if a not in ("engineering", "science", "health")),
    "tcd-laidlaw": tuple(area for area in AREAS if area != "health"),
    "tcd-kinsella": ("engineering",),
    "tcd-law-finance": ("law", "business"),
    "tcd-law-fund": ("law",),
    "tcd-plunkett": ("computing", "engineering"),
    "tcd-mba-merit": ("business",),
    "tcd-mba-30club": ("business",),
    "tcd-mba-mcdermott": ("business",),
    "tcd-mba-impact": ("business",),
    "tcd-mba-alumni": ("business",),
    "tcd-mba-cunningham": ("business",),
    "tud-barrett": ("engineering", "science", "social"),  # architecture, and planning
    "tud-elliott": ("engineering",),
    "tud-esb-trailblazher": ELECTRONICS_AND_COMPUTING,
    "tud-fortivum": ("engineering",),
    "tud-schneider": ("engineering",),
    "tud-sirus": ("engineering",),
    "tud-rhomberg": ("engineering",),
    "tud-wallace": ("engineering",),
    "tud-john-paul": QUANTITY_SURVEYING,
    "tud-linesight": QUANTITY_SURVEYING,
    "tud-henderson": QUANTITY_SURVEYING,
    "tud-huawei": ("computing", "science", "business"),  # the faculty also teaches maths
    "tud-intel-trailblazher": ELECTRONICS_AND_COMPUTING,
    "tud-intel": ELECTRONICS_AND_COMPUTING,
    "tud-jones": ("engineering", "creative"),  # drama and music too
    "tud-lee-hotels": ("hospitality", "business"),
    "tud-omara-walsh": ("hospitality", "business"),
    "tud-panelto": ("hospitality",),
    "tud-maria-wallace": ("business", "creative"),  # fashion buying
}


def with_subjects(examples: Examples) -> Examples:
    added = {}
    for name, (student, cases) in examples.items():
        award = name.split()[0].removeprefix("sch-roi-")
        if accepted := ACCEPTED.get(award):
            others = [area for area in AREAS if area not in accepted]
            added[name] = (
                student | {"study_area": accepted[0]},
                [
                    *cases,
                    *each("study_area", *accepted, gives=FITS),
                    *each("study_area", *others, gives=NO),
                ],
            )
    assert len(added) == len(ACCEPTED), "every award here needs a student of its own"
    return examples | added
