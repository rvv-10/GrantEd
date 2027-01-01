"""GET /api/v1/schemes and /api/v1/schemes/{id}, against the real research. Today is 25 Dec 2026."""

from typing import get_args

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine

from app.core import coverage
from app.core.vocabulary import Jurisdiction
from app.profile.fields import FIELDS
from app.schemes.schemas import MayFit
from scripts.load_research import read_research
from tests.integration.database.conftest import ARCHIVED, BACKEND, PUBLISHED, client_for

URL = "/api/v1/schemes"


def listed(client: TestClient, **filters: str) -> list[dict]:
    response = client.get(URL, params=filters)
    assert response.status_code == 200, response.text
    return response.json()


def read(client: TestClient, scheme_id: str) -> dict:
    response = client.get(f"{URL}/{scheme_id}")
    assert response.status_code == 200, response.text
    return response.json()


def test_only_published_schemes_are_listed_by_name(client: TestClient) -> None:
    schemes = listed(client)
    assert {scheme["id"] for scheme in schemes} == PUBLISHED
    assert [scheme["name"] for scheme in schemes] == [
        "Student Assistance Fund",
        "SUSI fee grant (undergraduate)",  # after "Student", whatever the server's language
        "UCD Cothrom na Féinne Scholarship (undergraduate)",
    ]
    fund = next(scheme for scheme in schemes if scheme["id"] == "SCH-ROI-SAF")
    assert (fund["provider"], fund["years"]) == ("Higher Education Authority", ["2026-27"])


def test_the_list_can_be_filtered(preview: TestClient) -> None:
    everything = listed(preview)
    both = listed(preview, jurisdiction="ROI", category="hardship")
    assert both == [
        scheme
        for scheme in everything
        if scheme["jurisdiction"] == "ROI" and scheme["category"] == "hardship"
    ]
    assert "SCH-ROI-SAF" in {scheme["id"] for scheme in both}


REPUBLIC = ["dcu", "maynooth", "tcd", "tudublin", "ucd"]


def test_only_the_republics_schemes_and_colleges_are_shown_for_now(
    preview: TestClient, published_database: Engine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """ADR 0011. The other half: opening in Northern Ireland takes nothing but the settings."""

    def look(client: TestClient) -> tuple[set[str], set[str], set[str]]:
        schemes = client.get(URL).json()
        questions = client.post("/api/v1/eligibility/questions", json={}).json()["questions"]
        college = next(question for question in questions if question["name"] == "college")
        return (
            {scheme["id"] for scheme in schemes},
            {question["name"] for question in questions},
            {choice["value"] for choice in college["choices"]},
        )

    schemes, questions, colleges = look(preview)
    northern = {"SCH-NI-TFL", "SCH-NI-QUB-BURSARY", "SCH-ROI-TCD-TITANIC", "SCH-ROI-TCD-EKENHEAD"}
    assert not any(scheme.startswith("SCH-NI") for scheme in schemes) and not schemes & northern
    assert colleges == {*REPUBLIC, "other"}
    only_for_the_north = {"household_income_gbp", "uk_immigration_status"}
    assert not questions & only_for_the_north
    for scheme in northern:
        assert preview.get(f"{URL}/{scheme}").status_code == 404

    monkeypatch.setattr(coverage, "OPEN_IN", frozenset(Jurisdiction))
    monkeypatch.setattr(coverage, "SCHEMES_FOR_LATER", frozenset())
    monkeypatch.setattr(coverage, "COLLEGES_FOR_LATER", frozenset())
    for everywhere in client_for(published_database, preview=True):
        schemes, questions, colleges = look(everywhere)
        assert northern < schemes and "qub" in colleges and only_for_the_north < questions


def test_a_scheme_is_ruled_out_for_a_college_only_by_its_own_rules(preview: TestClient) -> None:
    schemes = {scheme["id"]: scheme["may_fit"] for scheme in listed(preview)}
    college = {scheme_id: may_fit["college"] for scheme_id, may_fit in schemes.items()}
    assert college["SCH-ROI-UCD-CNF"] == ["ucd"]
    assert college["SCH-ROI-SUSI-FEE"] == [*REPUBLIC, "other"]
    assert college["SCH-ROI-SAF"] == [*REPUBLIC, "other"]
    level = {scheme_id: may_fit["study_level"] for scheme_id, may_fit in schemes.items()}
    assert level["SCH-ROI-SUSI-FEE"] == ["undergraduate"]
    assert level["SCH-ROI-SAF"] == ["undergraduate", "postgraduate"]


def test_the_list_offers_every_college_and_level_the_questions_do() -> None:
    offered = {
        name: set(get_args(get_args(field.annotation)[0]))
        for name, field in MayFit.model_fields.items()
    }
    assert offered == {name: set(FIELDS[name].choices) for name in offered}


def test_the_list_says_if_applications_are_open(preview: TestClient) -> None:
    windows = {scheme["id"]: scheme["windows"] for scheme in listed(preview)}
    assert [window["status"] for window in windows["SCH-ROI-SUSI-FEE"]] == ["closed"]


def test_the_list_says_what_each_scheme_is_worth(preview: TestClient) -> None:
    schemes = {scheme["id"]: scheme for scheme in listed(preview)}
    bursary = schemes["SCH-ROI-1916"]
    assert [amount["amount"] for amount in bursary["amounts"]] == ["5000.00", "2000.00"]
    assert bursary["amounts_note"] is None
    assert schemes["SCH-ROI-SAF"]["amounts"] == []
    assert schemes["SCH-ROI-SAF"]["amounts_note"].startswith("HEA publishes no amount")


@pytest.mark.parametrize("filters", [{"jurisdiction": "FR"}, {"category": "free money"}])
def test_an_unknown_filter_is_refused(client: TestClient, filters: dict) -> None:
    assert client.get(URL, params=filters).status_code == 422


def test_a_hidden_scheme_looks_exactly_like_one_that_does_not_exist(client: TestClient) -> None:
    missing = client.get(f"{URL}/SCH-NOPE")
    assert missing.status_code == 404
    for hidden in ("SCH-ROI-1916", ARCHIVED, "SCH-ROI-RTC"):
        response = client.get(f"{URL}/{hidden}")
        assert (response.status_code, response.json()) == (404, missing.json())


@pytest.mark.parametrize("bad", ["%00", "SCH-ROI-SAF%00", "sch-roi-saf", "%FF", "💸", "A" * 5000])
def test_a_malformed_id_is_not_found(client: TestClient, bad: str) -> None:
    response = client.get(f"{URL}/{bad}")
    assert (response.status_code, response.json()) == (
        404,
        {"detail": "There's no scheme with that id."},
    )


def test_a_preview_never_shows_research_that_is_not_verified(preview: TestClient) -> None:
    assert read(preview, "SCH-ROI-1916")["published"] is False
    everything = {scheme["id"] for scheme in listed(preview)}
    versions = read_research(BACKEND.parent / "research").rows["scheme_versions"]
    waiting = [v for v in versions if v["verification_status"] != "verified"]
    assert waiting
    for version in waiting:
        scheme = version["scheme_id"]
        assert scheme not in everything or version["year"] not in read(preview, scheme)["years"]
    assert ARCHIVED not in everything


def test_a_scheme_shows_its_dates_amounts_rules_and_sources(preview: TestClient) -> None:
    grant = read(preview, "SCH-ROI-SUSI-MAINT")
    (version,) = grant["versions"]
    assert version["year"] == "2026-27"
    (window,) = version["windows"]
    assert (window["status"], window["closes_on"]) == ("closed", "2026-11-05")
    amounts = {amount["component"]: amount["amount"] for amount in version["amounts"]}
    assert amounts["Band 1, home under 30 km from college"] == "1818.44"
    (rule,) = version["rules"]
    assert (rule["claimant"], rule["rule"]["kind"]) == ("student", "all")
    assert "operator" not in str(rule)
    facts = {fact["fact"]: fact for fact in version["facts"]}
    assert facts["application.method"]["source"]["url"].startswith("https://www.susi.ie/")
    assert any(fact.startswith("rule.") and fact.endswith(".increase") for fact in facts)
    assert all(source["last_checked_on"] >= "2026-12-22" for source in grant["sources"])


def test_every_scheme_can_be_read_and_every_source_it_quotes_is_listed(
    preview: TestClient,
) -> None:
    for scheme in listed(preview):
        detail = read(preview, scheme["id"])
        assert detail["versions"], scheme["id"]
        cited = set()

        def collect(value: object, cited: set = cited) -> None:
            if isinstance(value, dict):
                if "quote" in value:
                    cited.add(value["source"]["id"])
                value = list(value.values())
            if isinstance(value, list):
                for item in value:
                    collect(item)

        collect(detail)
        assert cited == {source["id"] for source in detail["sources"]}, scheme["id"]


def test_no_amounts_comes_with_the_reason(client: TestClient) -> None:
    (version,) = read(client, "SCH-ROI-SAF")["versions"]
    assert version["amounts"] == []
    assert version["missing"]["amounts"] == "not_stated"
    assert "Each college decides" in version["amounts_note"]
    assert version["windows"][0]["status"] == "check"


def test_a_link_to_an_unpublished_scheme_keeps_the_note_but_not_the_id(
    client: TestClient, preview: TestClient
) -> None:
    (hidden,) = read(client, "SCH-ROI-SUSI-FEE")["relationships"]
    assert (hidden["related_scheme_id"], hidden["related_scheme_name"]) == (None, None)
    assert hidden["note"] and hidden["quote"]
    assert "SCH-ROI-SUSI-MAINT" not in client.get(f"{URL}/SCH-ROI-SUSI-FEE").text
    (shown,) = read(preview, "SCH-ROI-SUSI-FEE")["relationships"]
    assert shown["related_scheme_id"] == "SCH-ROI-SUSI-MAINT"
    assert shown["related_scheme_name"] == "SUSI maintenance grant (undergraduate)"
