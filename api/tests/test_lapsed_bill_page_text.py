from datetime import date

from enums import ActHistoryEntryKind, BillStage, ReportType
from middleware import page_text
from schemas.act import (
    ActEntryBillData,
    ActEntryData,
    ActEntryLinkedBillData,
    ActEntryReportData,
    GetActResponse,
)
from schemas.select_committee_report import SelectCommitteeReportData

_ACT_TITLE = "Maintenance of Religious Harmony Act 1990"
_SSO_URL = "https://sso.agc.gov.sg/Act/MRHA1990"
_LAPSED_BILL_TEXT_URL = "https://example.test/lapsed"
_PASSED_BILL_TEXT_URL = "https://example.test/passed"


def _get_report(
    report_slug: str, sitting_date: date, stages: list[BillStage]
) -> ActEntryReportData:
    return ActEntryReportData(
        report_slug=report_slug,
        title="MAINTENANCE OF RELIGIOUS HARMONY BILL",
        subtitle="",
        report_type=ReportType.BILL,
        sitting_date=sitting_date,
        stages=stages,
    )


def _get_lapsed_bill(
    select_committee_reports: list[SelectCommitteeReportData],
) -> ActEntryLinkedBillData:
    return ActEntryLinkedBillData(
        bill_key="lapsed-1",
        title="MAINTENANCE OF RELIGIOUS HARMONY BILL",
        first_sitting_date=date(1990, 1, 15),
        last_sitting_date=date(1990, 2, 23),
        is_passed=False,
        bill_text_url=_LAPSED_BILL_TEXT_URL,
        act_count=3,
        reports=[
            _get_report("lapsed-1", date(1990, 1, 15), [BillStage.FIRST_READING]),
            _get_report(
                "lapsed-2", date(1990, 2, 22), [BillStage.SECOND_READING_ORDER]
            ),
            _get_report("lapsed-3", date(1990, 2, 23), []),
        ],
        select_committee_reports=select_committee_reports,
    )


def _get_act(
    select_committee_reports: list[SelectCommitteeReportData],
) -> GetActResponse:
    return GetActResponse(
        sso_code="MRHA1990",
        title=_ACT_TITLE,
        sso_url=_SSO_URL,
        repeal_status=None,
        repeal_date=None,
        entries=[
            ActEntryData(
                ordinal=1,
                kind=ActHistoryEntryKind.ACT,
                printed_title=_ACT_TITLE,
                printed_law_number="Act 15 of 1990",
                printed_bill_number=None,
                first_reading_date=None,
                second_reading_date=None,
                third_reading_date=None,
                commencement_date=date(1992, 3, 31),
                bill_link_source=None,
                bill=ActEntryBillData(
                    bill_key="passed-1",
                    title="MAINTENANCE OF RELIGIOUS HARMONY BILL",
                    first_sitting_date=date(1990, 6, 12),
                    last_sitting_date=date(1990, 11, 9),
                    is_passed=True,
                    bill_text_url=_PASSED_BILL_TEXT_URL,
                    act_count=1,
                    reports=[
                        _get_report(
                            "passed-1", date(1990, 6, 12), [BillStage.FIRST_READING]
                        ),
                        _get_report(
                            "passed-2", date(1990, 11, 9), [BillStage.THIRD_READING]
                        ),
                    ],
                    select_committee_reports=[],
                    lapsed_bills=[_get_lapsed_bill(select_committee_reports)],
                ),
            )
        ],
        bill=None,
        bills=[],
    )


def _get_list_items(act_html: str) -> list[str]:
    return [line for line in act_html.split("\n") if line.startswith("<li>")]


def test_a_lapsed_bills_readings_are_dated_rows_in_date_order_with_the_rest() -> None:
    items = _get_list_items(page_text._get_act_html(_get_act([])))

    assert [
        item.split("/reports/")[1].split('"')[0] if "/reports/" in item else "In force"
        for item in items
    ] == ["In force", "passed-2", "passed-1", "lapsed-3", "lapsed-2", "lapsed-1"]


def test_lapsed_stands_on_the_newest_row_of_the_lapsed_bill_only() -> None:
    items = _get_list_items(page_text._get_act_html(_get_act([])))

    assert [("(Lapsed)" in item) for item in items] == [
        False,
        False,
        False,
        True,
        False,
        False,
    ]
    assert "Also changed" not in " ".join(items)


def test_lapsed_stands_on_a_select_committee_report_that_is_the_newest_row() -> None:
    select_committee_report = SelectCommitteeReportData(
        parliament_report_id=286,
        presentation_date=date(1990, 8, 16),
        pdf_url="https://example.test/report-286.pdf",
    )

    items = _get_list_items(
        page_text._get_act_html(_get_act([select_committee_report]))
    )

    assert [("(Lapsed)" in item) for item in items] == [
        False,
        False,
        True,
        False,
        False,
        False,
        False,
    ]
    assert "Select Committee report" in items[2]
    assert items[2].endswith("(Lapsed)</li>")


def test_each_bill_text_link_stays_on_its_own_first_reading() -> None:
    items = _get_list_items(page_text._get_act_html(_get_act([])))

    assert [
        ("/reports/passed-1" in item, _PASSED_BILL_TEXT_URL in item) for item in items
    ] == [
        (False, False),
        (False, False),
        (True, True),
        (False, False),
        (False, False),
        (False, False),
    ]
    assert _LAPSED_BILL_TEXT_URL in items[5]
    assert "/reports/lapsed-1" in items[5]
