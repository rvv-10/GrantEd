"""POST /api/v1/eligibility/questions: which questions are still worth asking."""

import random

import pytest
from fastapi.testclient import TestClient

from app.profile.questionnaire import ORDER

URL = "/api/v1/eligibility/questions"


def ask(client: TestClient, answers: dict) -> dict[str, dict]:
    response = client.post(URL, json=answers)
    assert response.status_code == 200, response.text
    return {question["name"]: question for question in response.json()["questions"]}


def test_the_first_question_is_the_college_and_the_order_is_fixed(preview: TestClient) -> None:
    names = list(ask(preview, {}))
    assert names[0] == "college"
    assert names == [name for name in ORDER if name in names]


def test_a_choice_has_words_and_the_value_to_send_back(preview: TestClient) -> None:
    college = ask(preview, {})["college"]
    assert college["topic"] == "The basics"
    assert {"value": "ucd", "label": "University College Dublin (UCD)"} in college["choices"]
    assert (college["lowest"], college["sensitive"]) == (None, False)
    years = ask(preview, {})["course_length_years"]
    assert (years["choices"], years["lowest"], years["highest"]) == ([], 0, 10)


def test_a_known_college_settles_where_it_is(preview: TestClient) -> None:
    assert "study_jurisdiction" in ask(preview, {"college": "other"})
    assert "study_jurisdiction" not in ask(preview, {"college": "qub"})
    # If they somehow say both, the college wins: a contradiction can't pick which rules apply.
    both = ask(preview, {"college": "qub", "study_jurisdiction": "ROI"})
    assert both == ask(preview, {"college": "qub"})


def test_an_answer_removes_the_questions_it_settles(preview: TestClient) -> None:
    before = ask(preview, {"college": "ucd"})
    after = ask(preview, {"college": "ucd", "study_level": "postgraduate"})
    assert "is_woman" in before
    assert "is_woman" not in after  # only the undergraduate scholarship asks
    assert set(after) < set(before)


def test_income_bands_come_from_this_households_limits(preview: TestClient) -> None:
    student = {
        "college": "ucd",
        "study_level": "undergraduate",
        "study_mode": "full_time",
        "dependent_children": 1,
        "other_household_students": 0,
    }
    small = [c["label"] for c in ask(preview, student)["household_income_eur"]["choices"]]
    assert small[0].startswith("Less than €")
    assert small[-1].endswith(" or more")
    larger = ask(preview, {**student, "other_household_students": 2})["household_income_eur"]
    assert "€120,000 or more" in small
    assert "€129,900 or more" in [choice["label"] for choice in larger["choices"]]  # + 2 × €4,950


def test_only_published_rules_ask_questions(client: TestClient) -> None:
    """The three published schemes ask fewer questions than every verified one."""
    assert 0 < len(ask(client, {})) < 31


def test_a_changed_answer_names_the_ones_it_makes_pointless(preview: TestClient) -> None:
    def unneeded(answers: dict) -> list[str]:
        return preview.post(URL, json=answers).json()["unneeded"]

    student = {"college": "ucd", "study_level": "undergraduate", "study_mode": "full_time"}
    answers = {**student, "citizenship": "irish", "is_first_year": True, "is_woman": False}
    assert unneeded(answers) == []
    # Undergraduate becomes postgraduate, so the undergraduate awards no longer matter.
    assert "is_woman" in unneeded({**answers, "study_level": "postgraduate"})
    # They said "another college" and Belfast, then changed the college to UCD.
    assert unneeded({"college": "ucd", "study_jurisdiction": "NI"}) == ["study_jurisdiction"]


def test_the_count_of_possible_schemes_only_goes_down_and_matches_the_results(
    preview: TestClient,
) -> None:
    def possible(answers: dict) -> tuple[int, int]:
        counts = preview.post(URL, json=answers).json()["still_possible"]
        return sum(c["possible"] for c in counts), sum(c["total"] for c in counts)

    everything = len(preview.get("/api/v1/schemes").json())
    assert possible({}) == (everything, everything)
    answers: dict = {}
    last = everything
    for name, value in [
        ("college", "ucd"),
        ("study_level", "undergraduate"),
        ("ordinary_residence", "ROI"),
        ("citizenship", "irish"),
        ("rent_payer", "nobody"),
    ]:
        answers[name] = value
        left, total = possible(answers)
        assert (left <= last, total) == (True, everything)
        last = left
    results = preview.post("/api/v1/eligibility/evaluate", json=answers).json()["results"]
    fits = {
        result["scheme_id"]
        for result in results
        if result["group"] != "not_matched" and not result["needs_exception"]
    }
    assert 0 < last == len(fits) < everything


def test_bad_answers_are_refused(preview: TestClient) -> None:
    response = preview.post(URL, json={"college": "987654"})
    assert response.status_code == 422
    assert "987654" not in response.text


@pytest.mark.parametrize("seed", range(8))
def test_a_whole_questionnaire_ends_and_repeats_nothing(preview: TestClient, seed: int) -> None:
    """Made-up students answer at random and skip about one question in five."""
    chance = random.Random(seed)
    answers: dict[str, object] = {}
    seen: list[str] = []
    skipped: set[str] = set()
    while waiting := [q for name, q in ask(preview, answers).items() if name not in skipped]:
        question = waiting[0]
        assert question["name"] not in seen, "asked twice"
        seen.append(question["name"])
        if chance.random() < 0.2:
            skipped.add(question["name"])
        elif question["choices"]:
            answers[question["name"]] = chance.choice(question["choices"])["value"]
            if question["needs_consent"]:
                answers["agrees_to_health_use"] = True
        else:
            answers[question["name"]] = chance.randint(question["lowest"], 8)
    assert preview.post(URL, json=answers).json()["unneeded"] == []
    # Nothing left that an answer could change, except what the student chose to skip.
    results = preview.post("/api/v1/eligibility/evaluate", json=answers).json()["results"]
    assert {name for result in results for name in result["questions"]} <= skipped
