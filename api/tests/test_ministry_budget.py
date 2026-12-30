from datetime import date, datetime
from typing import Optional

import pytest
from sqlmodel import Session

from database.budget_report import BudgetReport
from database.report import Report
from enums import BudgetReportKind, BudgetSide, ReportType
from middleware import ministry_budget, page_text
from middleware.budget_head_ministry import get_budget_head_to_budget_head_ministry
from middleware.ministry_page import (
    MinistryPage,
    MinistryPageKind,
    MinistryPagePart,
    MinistryPageReading,
)
from schemas.budget import BudgetDebateData
from schemas.office import GetMinistryResponse, MinistryBudgetHeadData

_TAKEN_DOWN_REPORT_ID = 99


def _get_part(
    name: str, start_date: Optional[date], end_date: Optional[date]
) -> MinistryPagePart:
    return MinistryPagePart(
        name=name,
        start_date=start_date,
        end_date=end_date,
        renamed_to=None,
        lane_ranges=[],
    )


def _get_page(slug: str, parts: list[MinistryPagePart]) -> MinistryPage:
    return MinistryPage(
        slug=slug, name=parts[-1].name, kind=MinistryPageKind.MINISTRY, parts=parts
    )


def _get_reading() -> MinistryPageReading:
    return MinistryPageReading(
        ministry_pages=[
            _get_page(
                "transport",
                [
                    _get_part("Communications", None, date(1985, 1, 2)),
                    _get_part(
                        "Communications and Information",
                        date(1985, 1, 2),
                        date(1990, 11, 28),
                    ),
                    _get_part("Transport", date(2001, 11, 23), None),
                ],
            ),
            _get_page(
                "digital-development-and-information",
                [
                    _get_part(
                        "Communications and Information",
                        date(2012, 11, 1),
                        date(2024, 7, 8),
                    ),
                    _get_part(
                        "Digital Development and Information", date(2024, 7, 8), None
                    ),
                ],
            ),
            _get_page(
                "sustainability-and-the-environment",
                [
                    _get_part("Environment", None, date(2004, 9, 1)),
                    _get_part(
                        "Sustainability and the Environment", date(2020, 7, 27), None
                    ),
                ],
            ),
            _get_page("law", [_get_part("Law", None, None)]),
            _get_page(
                "national-development",
                [_get_part("National Development", None, None)],
            ),
            _get_page(
                "prime-ministers-office",
                [_get_part("Prime Minister's Office", None, None)],
            ),
        ],
        latest_sitting_date=date(2026, 11, 3),
        ministry_id_to_ministry={},
        ministry_see_alsos=[],
        printed_range_id_and_lane_name_to_page_slug={},
    )


def _get_budget_report(
    row_id: int,
    financial_year: int,
    body_printed: Optional[str],
    head_code: Optional[str],
) -> BudgetReport:
    return BudgetReport(
        id=row_id,
        financial_year=financial_year,
        kind=BudgetReportKind.HEAD_DEBATE,
        body_printed=body_printed,
        head_code=head_code,
        is_on_account=False,
        sprs_report_id=f"budget-{row_id}#",
    )


def _get_slug_to_heads(
    monkeypatch: pytest.MonkeyPatch, budget_reports: list[BudgetReport]
) -> dict[str, list[MinistryBudgetHeadData]]:
    class _FakeBudgetReport:
        def __init__(self, session: Session):
            pass

        def get_all_by_kind_and_is_on_account_excluding_report_ids(
            self,
            kind: BudgetReportKind,
            is_on_account: bool,
            excluded_report_ids: list[int],
        ) -> list[BudgetReport]:
            assert kind == BudgetReportKind.HEAD_DEBATE
            assert is_on_account is False
            assert excluded_report_ids == [_TAKEN_DOWN_REPORT_ID]
            return budget_reports

    class _FakeReport:
        def __init__(self, session: Session):
            pass

        def get_all_by_report_ids(self, report_ids: list[str]) -> list[Report]:
            return [
                Report(
                    id=budget_report.id,
                    volume_number=1,
                    parliament_number=1,
                    sitting_date=datetime(
                        budget_report.financial_year, 3, budget_report.id
                    ),
                    speech_number=1,
                    title="BUDGET",
                    report_id=budget_report.sprs_report_id,
                    report_type=ReportType.BUDGET,
                    report_version="1",
                )
                for budget_report in budget_reports
                if budget_report.sprs_report_id in report_ids
            ]

    monkeypatch.setattr(ministry_budget, "CRUDBudgetReport", _FakeBudgetReport)
    monkeypatch.setattr(ministry_budget, "CRUDReport", _FakeReport)
    monkeypatch.setattr(
        ministry_budget,
        "get_taken_down_report_ids",
        lambda session: [_TAKEN_DOWN_REPORT_ID],
    )
    monkeypatch.setattr(
        ministry_budget, "_cached_ministry_page_slug_to_budget_heads", None
    )
    return ministry_budget.get_ministry_page_slug_to_budget_heads(
        _get_reading(), Session()
    )


def test_a_name_two_ministries_held_goes_to_the_one_that_held_it_at_the_date(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    slug_to_heads = _get_slug_to_heads(
        monkeypatch,
        [
            _get_budget_report(
                1, 2013, "Ministry of Communications and Information", "Q"
            ),
            _get_budget_report(
                2, 1990, "MINISTRY OF COMMUNICATIONS AND INFORMATION", "I"
            ),
        ],
    )

    assert {
        slug: [head.financial_year for head in heads]
        for slug, heads in slug_to_heads.items()
    } == {"digital-development-and-information": [2013], "transport": [1990]}


@pytest.mark.parametrize(
    ("body_printed", "expected_slugs"),
    [
        ("MINISTRY OF THE ENVIRONMENT", ["sustainability-and-the-environment"]),
        ("Ministry of Environment", ["sustainability-and-the-environment"]),
        ("PRIME MINISTER'S OFFICE", ["prime-ministers-office"]),
        ("Prime Minister’s Office", ["prime-ministers-office"]),
        ("PENSIONS", []),
        (None, []),
    ],
)
def test_the_printed_heading_finds_the_ministry(
    monkeypatch: pytest.MonkeyPatch,
    body_printed: Optional[str],
    expected_slugs: list[str],
) -> None:
    slug_to_heads = _get_slug_to_heads(
        monkeypatch, [_get_budget_report(1, 2000, body_printed, "M")]
    )

    assert list(slug_to_heads) == expected_slugs


def test_a_head_debated_over_two_days_is_one_row(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    slug_to_heads = _get_slug_to_heads(
        monkeypatch,
        [
            _get_budget_report(1, 2026, "Ministry of Transport", "W"),
            _get_budget_report(2, 2026, None, "W"),
            _get_budget_report(3, 2025, "Ministry of Transport", "W"),
        ],
    )

    assert slug_to_heads["transport"] == [
        MinistryBudgetHeadData(
            financial_year=2026,
            head_code="W",
            body_printed="Ministry of Transport",
            side=None,
            joined_ministry_name=None,
            debates=[
                BudgetDebateData(report_slug="budget-1", sitting_date=date(2026, 3, 1)),
                BudgetDebateData(report_slug="budget-2", sitting_date=date(2026, 3, 2)),
            ],
        ),
        MinistryBudgetHeadData(
            financial_year=2025,
            head_code="W",
            body_printed="Ministry of Transport",
            side=None,
            joined_ministry_name=None,
            debates=[
                BudgetDebateData(report_slug="budget-3", sitting_date=date(2025, 3, 3))
            ],
        ),
    ]


def test_a_ministry_page_text_lists_its_budget_debates() -> None:
    response = GetMinistryResponse(
        slug="transport",
        name="Transport",
        is_former=False,
        names=[],
        see_also=[],
        holders=[],
        is_ministry_with_questions=False,
        budget_heads=[
            MinistryBudgetHeadData(
                financial_year=2026,
                head_code="W",
                body_printed="Ministry of Transport",
                side=None,
                joined_ministry_name=None,
                debates=[
                    BudgetDebateData(
                        report_slug="budget-1", sitting_date=date(2026, 3, 4)
                    )
                ],
            )
        ],
    )

    assert (
        "<h2>Budget debates</h2>\n<ul>\n"
        '<li>Budget 2026<br><a href="/reports/budget-1">Ministry of Transport</a>, '
        '<a href="/reports/budget-1">4 March 2026</a></li>\n</ul>'
    ) in page_text._get_ministry_html(response, [])


@pytest.mark.parametrize(
    ("financial_year", "head_code", "expected_ministry_name"),
    [
        (1957, "49", "Health"),
        (1964, "41", "National Development"),
        (1972, "0703", "Communications"),
        (1972, "52", "Culture"),
        (1974, "U", "Law and National Development"),
        (1975, "J", "Prime Minister's Office"),
    ],
)
def test_the_table_gives_an_old_head_its_ministry(
    financial_year: int, head_code: str, expected_ministry_name: str
) -> None:
    budget_head_ministry = get_budget_head_to_budget_head_ministry()[
        (financial_year, head_code)
    ]

    assert budget_head_ministry.ministry_name == expected_ministry_name


# NOTE: 1956 is the first Budget year in the archive, and from 1977 a head is matched by its printed name
def test_the_table_covers_only_the_years_before_1977() -> None:
    financial_years = {
        financial_year
        for financial_year, _ in get_budget_head_to_budget_head_ministry()
    }

    assert financial_years == set(range(1956, 1977))


def test_a_head_named_for_a_department_goes_to_its_ministry(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    slug_to_heads = _get_slug_to_heads(
        monkeypatch,
        [
            _get_budget_report(1, 1973, "CIVIL AVIATION", "0703"),
            _get_budget_report(2, 1973, "PARLIAMENT", "0105"),
        ],
    )

    assert {
        slug: [head.body_printed for head in heads]
        for slug, heads in slug_to_heads.items()
    } == {"transport": ["CIVIL AVIATION"]}


def test_a_joined_ministry_goes_on_both_pages(monkeypatch: pytest.MonkeyPatch) -> None:
    slug_to_heads = _get_slug_to_heads(
        monkeypatch, [_get_budget_report(1, 1973, "LAND OFFICE", "1104")]
    )

    assert {
        slug: [head.joined_ministry_name for head in heads]
        for slug, heads in slug_to_heads.items()
    } == {
        "law": ["Law and National Development"],
        "national-development": ["Law and National Development"],
    }


def test_a_year_of_several_heads_names_each_in_the_page_text() -> None:
    item_html = page_text._get_ministry_budget_year_item_html(
        1965,
        [
            MinistryBudgetHeadData(
                financial_year=1965,
                head_code=head_code,
                body_printed="MINISTRY OF LAW",
                side=side,
                joined_ministry_name="Labour and Law",
                debates=[
                    BudgetDebateData(
                        report_slug=f"budget-{head_code}",
                        sitting_date=date(1964, 11, 17),
                    )
                ],
            )
            for head_code, side in (
                ("1101", BudgetSide.MAIN),
                ("02", BudgetSide.DEVELOPMENT),
            )
        ],
    )

    assert item_html == (
        "Budget 1965, Labour and Law<br>"
        '<a href="/reports/budget-1101">MINISTRY OF LAW</a>, '
        '<a href="/reports/budget-1101">17 November 1964</a><br>'
        "Development Estimates<br>"
        '<a href="/reports/budget-02">MINISTRY OF LAW</a>, '
        '<a href="/reports/budget-02">17 November 1964</a>'
    )


@pytest.mark.parametrize(
    ("financial_year", "body_printed", "head_code", "expected_slugs"),
    [
        (2026, "Ministry of National Development", "T", ["national-development"]),
        (2026, "Parliament", "F", []),
        (1966, None, "1101", ["law", "national-development"]),
    ],
)
def test_a_head_has_the_pages_of_the_ministries_that_list_its_debates(
    monkeypatch: pytest.MonkeyPatch,
    financial_year: int,
    body_printed: Optional[str],
    head_code: str,
    expected_slugs: list[str],
) -> None:
    budget_report = _get_budget_report(1, financial_year, body_printed, head_code)
    slug_to_heads = _get_slug_to_heads(monkeypatch, [budget_report])
    monkeypatch.setattr(
        ministry_budget, "get_ministry_page_reading", lambda session: _get_reading()
    )

    ministry_pages = ministry_budget.get_ministry_pages_by_budget_reports(
        [budget_report],
        {
            budget_report.sprs_report_id: Report(
                id=1,
                volume_number=1,
                parliament_number=1,
                sitting_date=datetime(financial_year, 3, 1),
                speech_number=1,
                title="BUDGET",
                report_id=budget_report.sprs_report_id,
                report_type=ReportType.BUDGET,
                report_version="1",
            )
        },
        Session(),
    )

    assert [ministry_page.slug for ministry_page in ministry_pages] == expected_slugs
    assert sorted(slug_to_heads) == sorted(expected_slugs)
