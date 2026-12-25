"""The website's types are made from the API as it is now."""

from scripts.export_openapi import PATH, describe


def test_the_website_has_the_current_api_description() -> None:
    assert PATH.read_text(encoding="utf-8") == describe(), (
        "the API changed: run `python -m scripts.export_openapi` in backend/, "
        "then `npm run types` in frontend/"
    )
