from typing import Any
from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event

from database.engine import engine
from middleware import response_cache, takedown
from utils.report_slug import get_normalised_report_slug

pytestmark = pytest.mark.database

_ACT_SSO_CODE = "MRHA1990"
_REPEALED_ACT_SSO_CODE = "CCBA1989"
_LAPSED_BILL_TITLE = "MAINTENANCE OF RELIGIOUS HARMONY BILL"
_LAPSED_READING_COUNT = 3
_PASSED_BILL_QUERY_FRAGMENT = "passed_bill_id IN"


def _get_report_path(report_slug: str) -> str:
    return f"/reports/{quote(report_slug, safe='')}"


def _get_lapsed_bill(act: dict[str, Any]) -> dict[str, Any]:
    entry_bills = [entry["bill"] for entry in act["entries"] if entry["bill"]]
    passed_bill = next(bill for bill in entry_bills if bill["lapsed_bills"])
    return passed_bill["lapsed_bills"][0]


def _get_passed_bill(act: dict[str, Any]) -> dict[str, Any]:
    entry_bills = [entry["bill"] for entry in act["entries"] if entry["bill"]]
    return next(bill for bill in entry_bills if bill["lapsed_bills"])


class _StatementRecorder:
    def __init__(self):
        self.statements: list[str] = []

    def __call__(
        self,
        connection: object,
        cursor: object,
        statement: str,
        parameters: object,
        context: object,
        executemany: bool,
    ) -> None:
        self.statements.append(statement)


def _count_statements(client: TestClient, path: str, fragment: str) -> int:
    recorder = _StatementRecorder()
    event.listen(engine, "before_cursor_execute", recorder)
    try:
        assert client.get(path).status_code == 200
    finally:
        event.remove(engine, "before_cursor_execute", recorder)
    return len(
        [statement for statement in recorder.statements if fragment in statement]
    )


def _take_down(monkeypatch: pytest.MonkeyPatch, *report_slugs: str) -> None:
    monkeypatch.setattr(
        takedown,
        "_TAKEN_DOWN_REPORT_SLUGS",
        frozenset(get_normalised_report_slug(slug) for slug in report_slugs),
    )
    monkeypatch.setattr(response_cache, "_cache_key_to_cached_response", {})


def test_an_act_page_lists_the_lapsed_bill_of_the_bill_that_passed(
    api_client: TestClient,
) -> None:
    act = api_client.get(f"/acts/{_ACT_SSO_CODE}").json()

    passed_bill = _get_passed_bill(act)
    lapsed_bill = passed_bill["lapsed_bills"][0]

    assert len(passed_bill["lapsed_bills"]) == 1
    assert lapsed_bill["title"] == _LAPSED_BILL_TITLE
    assert lapsed_bill["is_passed"] is False
    assert "lapsed_bills" not in lapsed_bill
    assert len(lapsed_bill["reports"]) == _LAPSED_READING_COUNT
    sitting_dates = [report["sitting_date"] for report in lapsed_bill["reports"]]
    assert sitting_dates == sorted(sitting_dates)
    assert lapsed_bill["last_sitting_date"] < passed_bill["first_sitting_date"]


def test_a_bill_that_never_lapsed_has_an_empty_list(api_client: TestClient) -> None:
    act = api_client.get(f"/acts/{_ACT_SSO_CODE}").json()

    other_bills = [
        entry["bill"]
        for entry in act["entries"]
        if entry["bill"] and not entry["bill"]["lapsed_bills"]
    ]

    assert other_bills
    assert all(bill["lapsed_bills"] == [] for bill in other_bills)


def test_a_repealed_act_page_lists_the_lapsed_bill_of_a_bill_in_bills(
    api_client: TestClient,
) -> None:
    act = api_client.get(f"/acts/{_REPEALED_ACT_SSO_CODE}").json()

    bills = [*act["bills"], *[entry["bill"] for entry in act["entries"]]]

    assert [
        len(bill["lapsed_bills"]) for bill in bills if bill and bill["lapsed_bills"]
    ] == [1]


def test_the_lapsed_bill_stays_out_of_the_bill_that_passed(
    api_client: TestClient,
) -> None:
    act = api_client.get(f"/acts/{_ACT_SSO_CODE}").json()
    passed_bill = _get_passed_bill(act)

    reports = [report["report_slug"] for report in passed_bill["reports"]]

    assert not set(reports) & {
        report["report_slug"] for report in _get_lapsed_bill(act)["reports"]
    }


def test_the_report_of_a_lapsed_bill_names_the_bill_that_passed(
    api_client: TestClient,
) -> None:
    act = api_client.get(f"/acts/{_ACT_SSO_CODE}").json()
    lapsed_report_slug = _get_lapsed_bill(act)["reports"][0]["report_slug"]

    bill = api_client.get(_get_report_path(lapsed_report_slug)).json()["bill"]

    assert bill["title"] == _LAPSED_BILL_TITLE
    assert bill["lapsed_bills"] == []
    assert bill["passed_bill"] is not None
    assert [act_data["sso_code"] for act_data in bill["passed_bill"]["acts"]] == [
        _ACT_SSO_CODE
    ]
    assert bill["acts"] == []
    assert "passed_bill" not in bill["passed_bill"]
    assert "report_part" not in bill["passed_bill"]


def test_the_report_of_the_bill_that_passed_lists_its_lapsed_bills(
    api_client: TestClient,
) -> None:
    act = api_client.get(f"/acts/{_ACT_SSO_CODE}").json()
    passed_bill = _get_passed_bill(act)
    lapsed_bill = _get_lapsed_bill(act)

    bill = api_client.get(
        _get_report_path(passed_bill["reports"][0]["report_slug"])
    ).json()["bill"]

    assert bill["passed_bill"] is None
    assert [lapsed["title"] for lapsed in bill["lapsed_bills"]] == [
        lapsed_bill["title"]
    ]
    assert [report["report_slug"] for report in bill["lapsed_bills"][0]["reports"]] == [
        report["report_slug"] for report in lapsed_bill["reports"]
    ]
    assert bill["lapsed_bills"][0]["bill_text_url"] == lapsed_bill["bill_text_url"]


def test_a_taken_down_report_leaves_the_lapsed_bill_on_both_pages(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    act = api_client.get(f"/acts/{_ACT_SSO_CODE}").json()
    lapsed_slugs = [
        report["report_slug"] for report in _get_lapsed_bill(act)["reports"]
    ]
    passed_slug = _get_passed_bill(act)["reports"][0]["report_slug"]

    _take_down(monkeypatch, lapsed_slugs[1])

    act_after = api_client.get(f"/acts/{_ACT_SSO_CODE}").json()
    report_after = api_client.get(_get_report_path(passed_slug)).json()["bill"]
    assert [
        report["report_slug"] for report in _get_lapsed_bill(act_after)["reports"]
    ] == [lapsed_slugs[0], lapsed_slugs[2]]
    assert [
        report["report_slug"] for report in report_after["lapsed_bills"][0]["reports"]
    ] == [lapsed_slugs[0], lapsed_slugs[2]]


def test_a_lapsed_bill_with_every_report_taken_down_is_left_out(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    act = api_client.get(f"/acts/{_ACT_SSO_CODE}").json()
    lapsed_slugs = [
        report["report_slug"] for report in _get_lapsed_bill(act)["reports"]
    ]
    passed_slug = _get_passed_bill(act)["reports"][0]["report_slug"]

    _take_down(monkeypatch, *lapsed_slugs)

    act_after = api_client.get(f"/acts/{_ACT_SSO_CODE}").json()
    assert [
        bill["lapsed_bills"]
        for bill in [entry["bill"] for entry in act_after["entries"]]
        if bill
    ] == [[] for entry in act_after["entries"] if entry["bill"]]
    report_after = api_client.get(_get_report_path(passed_slug)).json()["bill"]
    assert report_after["lapsed_bills"] == []


def test_a_taken_down_report_of_the_bill_that_passed_leaves_the_lapsed_bill_alone(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    act = api_client.get(f"/acts/{_ACT_SSO_CODE}").json()
    passed_slug = _get_passed_bill(act)["reports"][0]["report_slug"]
    lapsed_count = len(_get_lapsed_bill(act)["reports"])

    _take_down(monkeypatch, passed_slug)

    act_after = api_client.get(f"/acts/{_ACT_SSO_CODE}").json()
    assert len(_get_lapsed_bill(act_after)["reports"]) == lapsed_count


def test_an_act_page_reads_every_lapsed_bill_in_one_query(
    api_client: TestClient,
) -> None:
    assert (
        _count_statements(
            api_client, f"/acts/{_ACT_SSO_CODE}", _PASSED_BILL_QUERY_FRAGMENT
        )
        == 1
    )


def test_a_report_page_reads_its_linked_bills_in_one_query(
    api_client: TestClient,
) -> None:
    act = api_client.get(f"/acts/{_ACT_SSO_CODE}").json()
    report_path = _get_report_path(_get_lapsed_bill(act)["reports"][0]["report_slug"])

    assert _count_statements(api_client, report_path, _PASSED_BILL_QUERY_FRAGMENT) == 1
