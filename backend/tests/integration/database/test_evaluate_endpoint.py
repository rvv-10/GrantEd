"""POST /api/v1/eligibility/evaluate, against the real research in a real database."""

import logging
from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, event, insert
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session

from app.api.dependencies import today
from app.core.memory import Memory
from app.institutions.models import Organisation
from tests.integration.database.conftest import PUBLISHED
from tests.integration.database.test_load_research import contents

URL = "/api/v1/eligibility/evaluate"
TAKES_ANSWERS = pytest.mark.parametrize("url", [URL, "/api/v1/eligibility/questions"])
STUDENT = {
    "college": "ucd",
    "study_jurisdiction": "ROI",
    "study_level": "undergraduate",
    "study_mode": "full_time",
    "is_first_year": True,
    "ordinary_residence": "ROI",
    "citizenship": "irish",
    "residence_last_5_years": "roi",
    "household_income_eur": {"low": 41357, "high": 41358},
    "course_length_years": 4,
    "course_nfq_level": 8,
    "fee_status": "free_fees",
    "course_above_highest_award": True,
}


def assess(client: TestClient, answers: dict) -> dict[str, dict]:
    response = client.post(URL, json=answers)
    assert response.status_code == 200, response.text
    return {result["scheme_id"]: result for result in response.json()["results"]}


def test_only_published_versions_are_used(client: TestClient) -> None:
    results = assess(client, STUDENT)
    assert set(results) == PUBLISHED
    assert all(result["published"] for result in results.values())


def test_a_preview_adds_verified_versions_and_says_so(preview: TestClient) -> None:
    results = assess(preview, STUDENT)
    assert results["SCH-ROI-SAF"]["published"] is True
    assert results["SCH-ROI-1916"]["published"] is False
    assert "SCH-NI-SCL" not in results


def test_a_student_gets_grouped_and_explained_results(client: TestClient) -> None:
    body = client.post(URL, json=STUDENT).json()
    assert "not an official decision" in body["notice"]
    groups = {result["scheme_id"]: result["group"] for result in body["results"]}
    assert groups == {
        "SCH-ROI-SAF": "potentially_eligible",
        "SCH-ROI-UCD-CNF": "potentially_eligible",
        "SCH-ROI-SUSI-FEE": "more_information_needed",
    }
    assert body["results"][-1]["scheme_id"] == "SCH-ROI-SUSI-FEE"
    fund = next(r for r in body["results"] if r["scheme_id"] == "SCH-ROI-SAF")
    assert (fund["year"], fund["claimant"], fund["questions"]) == ("2026-27", "student", [])
    assert "college_decides" in [check["id"] for check in fund["checks"]]
    reason = next(r for r in fund["met"] if r["id"] == "college_takes_part")
    assert reason["result"] == "TRUE"
    assert reason["source"]["url"].startswith("https://hea.ie/")
    assert reason["quote"]


def test_a_result_has_what_a_student_needs_to_act_on_it(client: TestClient) -> None:
    client.app.dependency_overrides[today] = lambda: date(2026, 11, 5)
    grant = assess(client, STUDENT)["SCH-ROI-SUSI-FEE"]
    assert [(w["status"], w["closes_on"]) for w in grant["windows"]] == [("open", "2026-11-05")]
    client.app.dependency_overrides[today] = lambda: date(2026, 11, 6)
    grant = assess(client, STUDENT)["SCH-ROI-SUSI-FEE"]
    assert [window["status"] for window in grant["windows"]] == ["closed"]
    assert grant["late_applications"]
    assert "SUSI" in grant["provider"] and grant["category"] == "government_grant"
    assert "6270.00" in [amount["amount"] for amount in grant["amounts"]]
    assert grant["application_method"] and grant["required_documents"]
    fund = assess(client, STUDENT)["SCH-ROI-SAF"]
    assert fund["amounts"] == [] and fund["amounts_note"]


def test_a_note_is_shown_with_its_own_source_and_never_without_one(preview: TestClient) -> None:
    results = assess(preview, STUDENT | {"residence_last_5_years": "uk_eu_eea_swiss"})
    (reason,) = [
        reason
        for reason in results["SCH-ROI-SUSI-MAINT"]["unmet"]
        if reason["id"] == "lived_in_ireland"
    ]
    assert "You can still get its fee grant" in reason["note"]["text"]
    assert reason["note"]["source"]["id"] == "SRC-SUSI-RESIDENCY" and reason["note"]["quote"]
    detail = str(preview.get("/api/v1/schemes/SCH-ROI-SUSI-MAINT").json())
    assert "You can still get its fee grant" in detail
    assert "is Claude's interpretation" not in detail  # a note for whoever checks the record


def test_a_closed_scheme_comes_after_the_others_in_its_group(preview: TestClient) -> None:
    results = preview.post(URL, json=STUDENT).json()["results"]
    waiting = [
        (r["scheme_id"], {window["status"] for window in r["windows"]} == {"closed"})
        for r in results
        if r["group"] == "more_information_needed" and not r["needs_exception"]
    ]
    assert ("SCH-ROI-1916", True) in waiting  # by name alone, it would be first
    is_closed = [closed for _, closed in waiting]
    assert is_closed == sorted(is_closed) and False in is_closed


def test_a_missing_answer_is_asked_for_by_name(client: TestClient) -> None:
    grant = assess(client, STUDENT)["SCH-ROI-SUSI-FEE"]
    assert "course_on_susi_approved_list" in grant["questions"]
    assert "citizenship" not in grant["questions"]


def test_the_lines_match_the_rule_on_the_schemes_page(preview: TestClient) -> None:
    """The website reads the two side by side, so one that's missing would shift all the others."""

    def fits(items: list[dict], lines: list[dict]) -> bool:
        return len(items) == len(lines) and all(
            fits(item.get("items", []), line["lines"])
            for item, line in zip(items, lines, strict=True)
        )

    for answers in ({}, STUDENT, {**STUDENT, "college": "other"}):
        for result in preview.post(URL, json=answers).json()["results"]:
            scheme = preview.get(f"/api/v1/schemes/{result['scheme_id']}").json()
            (version,) = [v for v in scheme["versions"] if v["year"] == result["year"]]
            (rule,) = [r["rule"] for r in version["rules"] if r["claimant"] == result["claimant"]]
            assert fits(rule["items"] if rule.get("kind") == "all" else [rule], result["lines"])
            marks = {line["mark"] for line in result["lines"]}
            assert ("no" in marks) == (result["group"] == "not_matched")
            assert (marks == {"yes"}) == (result["group"] == "likely_eligible")
            assert ("open" in marks and "no" not in marks) == bool(result["questions"])


def test_a_line_is_open_only_while_an_answer_would_settle_it(client: TestClient) -> None:
    def mark(answers: dict) -> str:
        fund = assess(client, answers)["SCH-ROI-SAF"]
        (version,) = client.get("/api/v1/schemes/SCH-ROI-SAF").json()["versions"]
        (rule,) = version["rules"]
        places = [item.get("id") for item in rule["rule"]["items"]]
        return fund["lines"][places.index("college_takes_part")]["mark"]

    assert mark({}) == "open"
    assert mark(STUDENT) == "yes"
    assert mark({**STUDENT, "college": "other"}) == "ask"  # GrantEd doesn't know, so they'd ask


def test_an_unknown_college_is_a_check_and_not_a_question(client: TestClient) -> None:
    other = assess(client, {**STUDENT, "college": "other"})["SCH-ROI-SAF"]
    assert other["questions"] == []
    assert "college_takes_part" in [check["id"] for check in other["checks"]]
    nothing = assess(client, {})["SCH-ROI-SAF"]
    assert nothing["group"] == "more_information_needed"
    assert "college" in nothing["questions"]
    assert "college_takes_part" not in [check["id"] for check in nothing["checks"]]


def test_one_no_is_not_matched_and_asks_nothing_more(client: TestClient) -> None:
    result = assess(client, {"study_mode": "part_time"})["SCH-ROI-UCD-CNF"]
    assert result["group"] == "not_matched"
    assert (result["questions"], result["checks"]) == ([], [])
    assert [reason["id"] for reason in result["unmet"]] == ["full_time"]
    assert result["met"] == []


def test_a_scheme_for_other_colleges_is_counted_and_left_out(client: TestClient) -> None:
    everything = client.post(URL, json={"study_mode": "part_time"}).json()
    at_queens = client.post(URL, json={"study_mode": "part_time", "college": "qub"}).json()
    left_out = {r["scheme_id"] for r in everything["results"]} - {
        r["scheme_id"] for r in at_queens["results"]
    }
    assert everything["elsewhere"] == 0 and "SCH-ROI-UCD-CNF" in left_out
    assert at_queens["elsewhere"] == len(left_out)


def test_a_student_is_pointed_to_their_own_college(client: TestClient) -> None:
    page = client.post(URL, json={"college": "dcu"}).json()["money_page"]
    assert page["college"] == "Dublin City University"
    assert page["url"].startswith("https://www.dcu.ie/")
    for answers in ({}, {"college": "other"}):
        assert client.post(URL, json=answers).json()["money_page"] is None


@pytest.mark.parametrize(
    ("income", "near"),
    [
        ({"low": 0, "high": 58470}, False),  # under the limit
        ({"low": 58470, "high": 60000}, True),  # the first band over it
        ({"low": 60000, "high": None}, False),  # a band with another one in between
    ],
)
def test_only_the_first_band_over_the_limit_is_near_it(
    preview: TestClient, income: dict, near: bool
) -> None:
    grants = assess(preview, FIRST_YEAR | {"household_income_eur": income})
    assert grants["SCH-ROI-SUSI-MAINT"]["near_limit"] is near
    part_time = FIRST_YEAR | {"household_income_eur": income, "study_mode": "part_time"}
    assert not assess(preview, part_time)["SCH-ROI-SUSI-MAINT"]["near_limit"]


def test_a_wrong_answer_is_refused_with_the_reason(client: TestClient) -> None:
    response = client.post(URL, json={**STUDENT, "college": "987654"})
    assert response.status_code == 422
    (problem,) = response.json()["detail"]
    assert problem["field"] == ["body", "college"]
    assert "'tudublin', 'ucd' or 'other'" in problem["message"]
    assert "987654" not in response.text


@pytest.mark.parametrize(
    "body",
    [
        "",
        "{",
        "[]",
        "null",
        '{"college": null}',  # a skipped question is left out, not null
        '{"college_in_saf": true}',  # GrantEd looks this up, so it doesn't take a student's word
        '{"pps_number": "987654"}',  # nothing outside the list of questions gets in
        '{"dependent_children": "987654"}',
        '{"dependent_children": NaN}',
        '{"dependent_children": ' + "9" * 5000 + "}",
        '{"household_income_eur": {"low": 987654, "high": 987654}}',
        '{"college": ' + "[" * 100_000 + "]" * 100_000 + "}",
    ],
    ids=range(12),
)
def test_a_malformed_request_is_refused_without_repeating_it(client: TestClient, body: str) -> None:
    response = client.post(URL, content=body, headers={"Content-Type": "application/json"})
    assert response.status_code in (400, 422)
    assert "987654" not in response.text


# --- Nothing is stored (ADR 0001) -----------------------------------------------------------------


@TAKES_ANSWERS
def test_answers_change_nothing_in_the_database(
    client: TestClient, published_database: Engine, url: str
) -> None:
    with published_database.connect() as connection:
        before = contents(connection)
    assert client.post(url, json=STUDENT).status_code == 200
    with published_database.connect() as connection:
        assert contents(connection) == before


def test_postgresql_itself_refuses_a_write_from_the_api(client: TestClient) -> None:
    row = {"id": "ORG-X", "name": "X", "org_type": "charity", "jurisdiction": "ROI"}
    with (
        Session(client.app.state.engine) as session,
        pytest.raises(DBAPIError, match="read-only transaction"),
    ):
        session.execute(insert(Organisation).values(row))


@TAKES_ANSWERS
def test_no_answer_is_sent_to_the_database(client: TestClient, url: str) -> None:
    """The queries are the same for every student, so a database log can't tell them apart."""

    def queries_for(answers: dict, memory: Memory) -> list[str]:
        sent = []

        def note(_c: object, _k: object, statement: str, values: object, *_: object) -> None:
            sent.append(f"{statement} {values}")

        engine = client.app.state.engine
        client.app.state.memory = memory
        event.listen(engine, "before_cursor_execute", note)
        try:
            assert client.post(url, json=answers).status_code == 200
        finally:
            event.remove(engine, "before_cursor_execute", note)
        return sent

    students = (STUDENT, {"college": "qub"}, {})
    first = [queries_for(answers, Memory()) for answers in students]
    assert len(first[0]) > 3 and first[0] == first[1] == first[2]
    kept = Memory()
    queries_for(STUDENT, kept)
    later = [queries_for(answers, kept) for answers in students]
    assert len(later[0]) == 1 and later[0] == later[1] == later[2]


@TAKES_ANSWERS
def test_no_answer_reaches_a_log(
    client: TestClient, caplog: pytest.LogCaptureFixture, url: str
) -> None:
    """Even with every log turned right up."""
    caplog.set_level(logging.DEBUG)
    caplog.set_level(logging.DEBUG, logger="sqlalchemy.engine")
    assert client.post(url, json=STUDENT).status_code == 200
    text = "\n".join(record.getMessage() for record in caplog.records)
    assert "SELECT" in text and "POST eligibility." in text
    assert "41357" not in text and "41358" not in text


@TAKES_ANSWERS
def test_answers_cannot_be_sent_in_the_address(client: TestClient, url: str) -> None:
    assert client.get(url, params={"college": "ucd"}).status_code == 405


FIRST_YEAR = STUDENT | {
    "is_repeating": False,
    "receives_btea_or_vtos": False,
    "course_on_susi_approved_list": True,
    "first_time_in_higher_education": True,
    "dependent_children": 1,
    "other_household_students": 0,
}


def test_a_check_about_earlier_study_is_only_for_someone_who_studied_before(
    preview: TestClient,
) -> None:
    grant = assess(preview, FIRST_YEAR)["SCH-ROI-SUSI-MAINT"]
    assert (grant["group"], grant["checks"]) == ("likely_eligible", [])
    for earlier in (
        {"first_time_in_higher_education": False},
        {"is_first_year": False},
        {"course_nfq_level": 6},
    ):
        grant = assess(preview, FIRST_YEAR | earlier)["SCH-ROI-SUSI-MAINT"]
        assert grant["group"] == "potentially_eligible"
        assert [check["id"] for check in grant["checks"]] == ["earlier_study_and_time_limits"]


def test_an_income_band_over_the_limit_isnt_blamed_on_the_size_of_the_family(
    preview: TestClient,
) -> None:
    over = {"household_income_eur": {"low": 58470, "high": None}}
    grant = assess(preview, FIRST_YEAR | over)["SCH-ROI-SUSI-MAINT"]
    assert grant["group"] == "not_matched"
    assert [reason["id"] for reason in grant["unmet"]] == ["income_basic"]


def test_the_same_words_are_never_a_reason_twice(preview: TestClient) -> None:
    part_time = {"study_mode": "part_time", "study_level": "postgraduate"}
    for answers in (STUDENT, FIRST_YEAR, part_time, {**part_time, "study_jurisdiction": "ROI"}):
        for result in assess(preview, answers).values():
            for part in ("met", "unmet", "checks"):
                words = [reason["plain_english"] for reason in result[part]]
                assert len(words) == len(set(words)), (result["scheme_id"], part)
