from datetime import date, datetime
from typing import Optional

import pytest
from sqlmodel import Session

from database.bill_stage_line import BillStageLine
from database.budget_line import BudgetLine
from database.budget_report import BudgetReport
from database.report import Report
from enums import (
    BillStage,
    BudgetLineFlag,
    BudgetLineKind,
    BudgetReportKind,
    BudgetSide,
    ReportType,
)
from exceptions.budget import BudgetNotFoundException
from schemas.budget import GetBudgetResponse
from services import budget as budget_service

_YEAR = 2000


class _World:
    def __init__(self):
        self.reports: list[Report] = []
        self.budget_reports: list[BudgetReport] = []
        self.budget_lines: list[BudgetLine] = []
        self.bill_stage_lines: list[BillStageLine] = []
        self.moving_report_ids: list[str] = []
        self.taken_down_report_ids: list[int] = []
        self.query_name_to_excluded_report_ids: dict[str, list[int]] = {}

    def add_report(
        self,
        report_key: str,
        kind: BudgetReportKind,
        sitting_day: int,
        body_printed: Optional[str] = None,
        head_code: Optional[str] = None,
        financial_year: int = _YEAR,
        is_on_account: bool = False,
        title: Optional[str] = None,
    ) -> None:
        row_id = len(self.reports) + 1
        self.reports.append(
            Report(
                id=row_id,
                volume_number=1,
                parliament_number=1,
                sitting_date=datetime(financial_year, 3, sitting_day),
                speech_number=1,
                title=title or f"title of {report_key}",
                report_id=report_key + "#",
                report_type=ReportType.BUDGET,
                report_version="1",
            )
        )
        self.budget_reports.append(
            BudgetReport(
                id=row_id,
                financial_year=financial_year,
                kind=kind,
                body_printed=body_printed,
                head_code=head_code,
                is_on_account=is_on_account,
                sprs_report_id=report_key + "#",
            )
        )

    def add_line(
        self,
        report_key: str,
        kind: BudgetLineKind,
        head_printed: Optional[str] = None,
        head_code: Optional[str] = None,
        side: Optional[BudgetSide] = None,
        amount_printed: Optional[str] = None,
        wording_printed: Optional[str] = None,
        period_printed: Optional[str] = None,
        flag: Optional[BudgetLineFlag] = None,
        paper_printed: Optional[str] = None,
    ) -> None:
        row_id = len(self.budget_lines) + 1
        self.budget_lines.append(
            BudgetLine(
                id=row_id,
                ordinal=row_id,
                position=0,
                kind=kind,
                side=side,
                head_printed=head_printed,
                head_code=head_code,
                amount_printed=amount_printed,
                wording_printed=wording_printed,
                period_printed=period_printed,
                flag=flag,
                paper_printed=paper_printed,
                sprs_report_id=report_key + "#",
            )
        )


def _get_budget(world: _World, monkeypatch: pytest.MonkeyPatch) -> GetBudgetResponse:
    class _FakeBudgetReport:
        def __init__(self, session: Session):
            pass

        def get_all_by_financial_year_excluding_report_ids(
            self, financial_year: int, excluded_report_ids: list[int]
        ) -> list[BudgetReport]:
            world.query_name_to_excluded_report_ids["reports"] = excluded_report_ids
            return [
                budget_report
                for budget_report in world.budget_reports
                if budget_report.financial_year == financial_year
            ]

        def get_all_financial_years_by_financial_years_excluding_report_ids(
            self, financial_years: list[int], excluded_report_ids: list[int]
        ) -> list[int]:
            world.query_name_to_excluded_report_ids["neighbouring years"] = (
                excluded_report_ids
            )
            return [
                budget_report.financial_year
                for budget_report in world.budget_reports
                if budget_report.financial_year in financial_years
            ]

    class _FakeBudgetLine:
        def __init__(self, session: Session):
            pass

        def get_all_by_sprs_report_ids_excluding_report_ids(
            self, sprs_report_ids: list[str], excluded_report_ids: list[int]
        ) -> list[BudgetLine]:
            world.query_name_to_excluded_report_ids["lines"] = excluded_report_ids
            return [
                line
                for line in world.budget_lines
                if line.sprs_report_id in sprs_report_ids
            ]

    class _FakeReport:
        def __init__(self, session: Session):
            pass

        def get_all_by_report_ids(self, report_ids: list[str]) -> list[Report]:
            return [
                report for report in world.reports if report.report_id in report_ids
            ]

        def get_all_report_ids_by_report_ids_with_content_matching(
            self, report_ids: list[str], content_pattern: str
        ) -> list[str]:
            return [
                report_id
                for report_id in world.moving_report_ids
                if report_id in report_ids
            ]

    class _FakeBillStageLine:
        def __init__(self, session: Session):
            pass

        def get_all_by_sprs_report_ids_excluding_report_ids(
            self, sprs_report_ids: list[str], excluded_report_ids: list[int]
        ) -> list[BillStageLine]:
            world.query_name_to_excluded_report_ids["bill stage lines"] = (
                excluded_report_ids
            )
            return [
                stage_line
                for stage_line in world.bill_stage_lines
                if stage_line.sprs_report_id in sprs_report_ids
            ]

    monkeypatch.setattr(budget_service, "CRUDBudgetReport", _FakeBudgetReport)
    monkeypatch.setattr(budget_service, "CRUDBudgetLine", _FakeBudgetLine)
    monkeypatch.setattr(budget_service, "CRUDReport", _FakeReport)
    monkeypatch.setattr(budget_service, "CRUDBillStageLine", _FakeBillStageLine)
    monkeypatch.setattr(
        budget_service,
        "get_taken_down_report_ids",
        lambda session: world.taken_down_report_ids,
    )
    return budget_service.get_budget(_YEAR, Session())


def test_a_head_is_the_debates_that_share_its_number(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report(
        "first", BudgetReportKind.HEAD_DEBATE, 1, body_printed="LAW", head_code="R"
    )
    world.add_report(
        "unnumbered", BudgetReportKind.HEAD_DEBATE, 2, body_printed="AUDIT"
    )
    world.add_report("second", BudgetReportKind.HEAD_DEBATE, 3, head_code="R")

    [head_section] = _get_budget(world, monkeypatch).head_sections

    assert [
        (
            head.body_printed,
            head.head_printed,
            [debate.report_slug for debate in head.debates],
        )
        for head in head_section.heads
    ] == [("LAW", "R", ["first", "second"]), ("AUDIT", None, ["unnumbered"])]


def test_one_list_where_a_number_is_voted_on_both_sides(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("debate", BudgetReportKind.HEAD_DEBATE, 1, head_code="V")
    world.add_report("block", BudgetReportKind.HEADS_TOGETHER, 2)
    for side in (BudgetSide.MAIN, BudgetSide.DEVELOPMENT):
        world.add_line("debate", BudgetLineKind.HEAD_VOTE, "V", "V", side)
        for head_code in ("B", "V", "C"):
            world.add_line(
                "block", BudgetLineKind.HEAD_IN_BLOCK, head_code, head_code, side
            )

    [head_section] = _get_budget(world, monkeypatch).head_sections

    assert head_section.side is None
    assert [unnamed.heads_printed for unnamed in head_section.unnamed] == [["B", "C"]]


def test_two_lists_where_the_sides_number_their_heads_apart(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("main", BudgetReportKind.HEAD_DEBATE, 1, head_code="0601")
    world.add_report("development", BudgetReportKind.HEAD_DEBATE, 2, head_code="20")
    world.add_report("block", BudgetReportKind.HEADS_TOGETHER, 3)
    world.add_line("main", BudgetLineKind.HEAD_VOTE, "0601", "0601")
    world.add_line(
        "development",
        BudgetLineKind.HEAD_VOTE,
        "D 20",
        "20",
        BudgetSide.DEVELOPMENT,
    )
    world.add_line("block", BudgetLineKind.HEAD_IN_BLOCK, "0701", "0701")
    world.add_line(
        "block", BudgetLineKind.HEAD_IN_BLOCK, "21", "21", BudgetSide.DEVELOPMENT
    )

    head_sections = _get_budget(world, monkeypatch).head_sections

    assert [
        (
            head_section.side,
            [head.head_printed for head in head_section.heads],
            [unnamed.heads_printed for unnamed in head_section.unnamed],
        )
        for head_section in head_sections
    ] == [
        (BudgetSide.MAIN, ["0601"], [["0701"]]),
        (BudgetSide.DEVELOPMENT, ["D 20"], [["21"]]),
    ]


def test_a_head_with_no_line_takes_the_list_whose_numbers_are_as_long(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("main", BudgetReportKind.HEAD_DEBATE, 1, head_code="0601")
    world.add_report("unlined", BudgetReportKind.HEAD_DEBATE, 2, head_code="56")
    world.add_report("development", BudgetReportKind.HEAD_DEBATE, 3, head_code="20")
    world.add_line("main", BudgetLineKind.HEAD_VOTE, "0601", "0601")
    world.add_line(
        "development", BudgetLineKind.HEAD_VOTE, "20", "20", BudgetSide.DEVELOPMENT
    )

    head_sections = _get_budget(world, monkeypatch).head_sections

    assert [
        [head.head_printed for head in head_section.heads]
        for head_section in head_sections
    ] == [["0601"], ["56", "20"]]


def _add_head_debate(
    world: _World,
    report_key: str,
    sitting_day: int,
    head_code: str,
    head_printed: str,
    side: Optional[BudgetSide] = None,
) -> None:
    world.add_report(
        report_key, BudgetReportKind.HEAD_DEBATE, sitting_day, head_code=head_code
    )
    world.add_line(report_key, BudgetLineKind.HEAD_VOTE, head_printed, head_code, side)


def _get_listed_debates(
    budget: GetBudgetResponse,
) -> list[tuple[Optional[BudgetSide], list[tuple[Optional[str], list[str]]]]]:
    return [
        (
            head_section.side,
            [
                (head.head_printed, [debate.report_slug for debate in head.debates])
                for head in head_section.heads
            ],
        )
        for head_section in budget.head_sections
    ]


def test_development_debates_before_the_statement_are_a_list_of_their_own(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    _add_head_debate(world, "early-49", 1, "49", "D49", BudgetSide.DEVELOPMENT)
    _add_head_debate(world, "early-57", 1, "57", "D57", BudgetSide.DEVELOPMENT)
    _add_head_debate(world, "early-both", 1, "58", "58", BudgetSide.DEVELOPMENT)
    world.add_line("early-both", BudgetLineKind.HEAD_VOTE, "58", "58")
    world.add_report("statement", BudgetReportKind.STATEMENT, 2)
    _add_head_debate(world, "main-49", 3, "49", "49")
    _add_head_debate(world, "main-57", 3, "57", "57")

    assert _get_listed_debates(_get_budget(world, monkeypatch)) == [
        (
            BudgetSide.MAIN,
            [("58", ["early-both"]), ("49", ["main-49"]), ("57", ["main-57"])],
        ),
        (BudgetSide.DEVELOPMENT, [("D49", ["early-49"]), ("D57", ["early-57"])]),
    ]


def test_a_later_development_debate_of_a_split_year_joins_the_development_list(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    _add_head_debate(world, "early-49", 1, "49", "D49", BudgetSide.DEVELOPMENT)
    world.add_report("statement", BudgetReportKind.STATEMENT, 2)
    _add_head_debate(world, "main-49", 3, "49", "49")
    _add_head_debate(world, "late-60", 4, "60", "D60", BudgetSide.DEVELOPMENT)

    assert _get_listed_debates(_get_budget(world, monkeypatch)) == [
        (BudgetSide.MAIN, [("49", ["main-49"])]),
        (BudgetSide.DEVELOPMENT, [("D49", ["early-49"]), ("D60", ["late-60"])]),
    ]


def test_a_debate_with_no_line_takes_the_list_its_date_gives(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    _add_head_debate(world, "early-8", 1, "8", "D8", BudgetSide.DEVELOPMENT)
    world.add_report("early-13", BudgetReportKind.HEAD_DEBATE, 1, head_code="13")
    world.add_report("statement", BudgetReportKind.STATEMENT, 2)
    world.add_report("same-day-24", BudgetReportKind.HEAD_DEBATE, 2, head_code="24")
    _add_head_debate(world, "main-8", 3, "8", "8")

    assert _get_listed_debates(_get_budget(world, monkeypatch)) == [
        (BudgetSide.MAIN, [("24", ["same-day-24"]), ("8", ["main-8"])]),
        (BudgetSide.DEVELOPMENT, [("D8", ["early-8"]), ("13", ["early-13"])]),
    ]


def test_a_head_debated_in_one_list_is_voted_without_debate_in_the_other(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    _add_head_debate(world, "early-13", 1, "13", "D13", BudgetSide.DEVELOPMENT)
    world.add_report("statement", BudgetReportKind.STATEMENT, 2)
    world.add_report("block", BudgetReportKind.HEADS_TOGETHER, 3)
    world.add_line("block", BudgetLineKind.HEAD_IN_BLOCK, "13", "13")

    head_sections = _get_budget(world, monkeypatch).head_sections

    assert [
        (section.side, [unnamed.heads_printed for unnamed in section.unnamed])
        for section in head_sections
    ] == [(BudgetSide.MAIN, [["13"]]), (BudgetSide.DEVELOPMENT, [])]


def test_a_development_debate_after_the_statement_does_not_split_the_list(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("statement", BudgetReportKind.STATEMENT, 1)
    _add_head_debate(world, "main-49", 2, "49", "49")
    _add_head_debate(world, "development-49", 3, "49", "D49", BudgetSide.DEVELOPMENT)

    assert _get_listed_debates(_get_budget(world, monkeypatch)) == [
        (None, [("49", ["main-49", "development-49"])])
    ]


def test_heads_numbered_apart_keep_their_two_lists_after_a_statement(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("statement", BudgetReportKind.STATEMENT, 1)
    _add_head_debate(world, "main", 2, "0601", "0601")
    _add_head_debate(world, "development", 3, "20", "D 20", BudgetSide.DEVELOPMENT)

    assert _get_listed_debates(_get_budget(world, monkeypatch)) == [
        (BudgetSide.MAIN, [("0601", ["main"])]),
        (BudgetSide.DEVELOPMENT, [("D 20", ["development"])]),
    ]


def test_a_year_with_no_statement_is_not_split_by_date(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    _add_head_debate(world, "development-49", 1, "49", "D49", BudgetSide.DEVELOPMENT)
    _add_head_debate(world, "main-49", 3, "49", "49")

    assert _get_listed_debates(_get_budget(world, monkeypatch)) == [
        (None, [("49", ["development-49", "main-49"])])
    ]


def test_the_first_sitting_date_is_that_of_the_earliest_report(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("account", BudgetReportKind.HEAD_DEBATE, 1, is_on_account=True)
    world.add_report("statement", BudgetReportKind.STATEMENT, 2)
    world.add_report("head", BudgetReportKind.HEAD_DEBATE, 3, head_code="R")

    assert _get_budget(world, monkeypatch).first_sitting_date == date(2000, 3, 1)


def test_a_total_printed_twice_is_returned_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("estimates", BudgetReportKind.ESTIMATES, 1)
    for amount_printed, side, flag in (
        ("$1,000", None, None),
        ("$2.000", BudgetSide.DEVELOPMENT, BudgetLineFlag.FIGURE_MISPRINTED),
        ("$1,000", BudgetSide.MAIN, None),
        ("$2,000", BudgetSide.DEVELOPMENT, None),
    ):
        world.add_line(
            "estimates",
            BudgetLineKind.TOTAL,
            side=side,
            amount_printed=amount_printed,
            flag=flag,
        )

    totals = _get_budget(world, monkeypatch).totals

    assert [(total.side, total.amount_printed) for total in totals] == [
        (None, "$1,000"),
        (BudgetSide.DEVELOPMENT, "$2,000"),
    ]


def test_a_total_print_with_a_paper_number_is_kept_over_an_earlier_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("estimates", BudgetReportKind.ESTIMATES, 1)
    for amount_printed, flag, paper_printed in (
        ("$1,000", None, None),
        ("$1.000", BudgetLineFlag.FIGURE_MISPRINTED, "Cmd. 1"),
        ("$1,000", None, "Cmd. 2"),
        ("$1,000", None, "Cmd. 3"),
    ):
        world.add_line(
            "estimates",
            BudgetLineKind.TOTAL,
            amount_printed=amount_printed,
            flag=flag,
            paper_printed=paper_printed,
        )

    totals = _get_budget(world, monkeypatch).totals

    assert [(total.amount_printed, total.paper_printed) for total in totals] == [
        ("$1,000", "Cmd. 2")
    ]


def test_a_range_of_heads_voted_together_is_printed_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("debate", BudgetReportKind.HEAD_DEBATE, 1, head_code="16")
    world.add_report("block", BudgetReportKind.HEADS_TOGETHER, 2)
    world.add_line("block", BudgetLineKind.HEAD_IN_BLOCK, "3", "3")
    for head_code in ("14", "15", "16", "17", "18"):
        world.add_line(
            "block", BudgetLineKind.HEAD_IN_BLOCK, "14 to 18 inclusive", head_code
        )
    world.add_line("block", BudgetLineKind.HEAD_IN_BLOCK, "22", "22")

    [head_section] = _get_budget(world, monkeypatch).head_sections

    assert [unnamed.heads_printed for unnamed in head_section.unnamed] == [
        ["3", "14 to 18 inclusive", "22"]
    ]
    assert [head.head_printed for head in head_section.heads] == ["16"]


def test_a_misprinted_vote_line_shows_the_number_the_report_debates(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("debate", BudgetReportKind.HEAD_DEBATE, 1, head_code="O")
    world.add_line("debate", BudgetLineKind.HEAD_VOTE, "0", "O")

    [head_section] = _get_budget(world, monkeypatch).head_sections

    assert head_section.heads[0].head_printed == "O"


def test_a_vote_on_account_is_one_row_and_keeps_its_total(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report(
        "account-head", BudgetReportKind.HEAD_DEBATE, 1, is_on_account=True
    )
    world.add_report("account-total", BudgetReportKind.ESTIMATES, 2, is_on_account=True)
    world.add_report("statement", BudgetReportKind.STATEMENT, 3, title="STATEMENT")
    world.add_report(
        "statement-continued", BudgetReportKind.STATEMENT, 4, title="STATEMENT"
    )
    world.add_report("other-statement", BudgetReportKind.STATEMENT, 4)
    world.add_report("estimates", BudgetReportKind.ESTIMATES, 5)
    world.add_line(
        "account-total",
        BudgetLineKind.TOTAL,
        amount_printed="$1",
        wording_printed="on account",
    )
    world.add_line(
        "estimates",
        BudgetLineKind.TOTAL,
        amount_printed="$2",
        wording_printed="to complete the sum necessary",
        period_printed="1 January 2000 to 31 December 2000",
    )

    budget = _get_budget(world, monkeypatch)

    assert budget.vote_on_account is not None
    assert [
        (report.report_slug, report.sitting_date)
        for report in budget.vote_on_account.reports
    ] == [("account-head", date(2000, 3, 1)), ("account-total", date(2000, 3, 2))]
    assert budget.first_sitting_date == date(2000, 3, 1)
    assert budget.head_sections == []
    assert [
        (s.title, [(d.report_slug, d.sitting_date) for d in s.reports])
        for s in budget.statements
    ] == [
        (
            "STATEMENT",
            [
                ("statement", date(2000, 3, 3)),
                ("statement-continued", date(2000, 3, 4)),
            ],
        ),
        ("title of other-statement", [("other-statement", date(2000, 3, 4))]),
    ]
    assert [(t.amount_printed, t.wording_printed) for t in budget.totals] == [
        ("$1", "on account"),
        ("$2", "to complete the sum necessary"),
    ]
    assert budget.period_printed == "1 January 2000 to 31 December 2000"


def test_a_supply_bill_reading_carries_its_stages(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("reading", BudgetReportKind.SUPPLY_BILL, 1)
    world.bill_stage_lines = [
        BillStageLine(
            id=ordinal,
            stage=stage,
            printed_text="",
            ordinal=ordinal,
            sprs_report_id="reading#",
        )
        for ordinal, stage in enumerate(
            (BillStage.SECOND_READING_AGREED, BillStage.THIRD_READING), start=1
        )
    ]

    [supply_bill] = _get_budget(world, monkeypatch).supply_bill

    assert supply_bill.title == "title of reading"
    assert supply_bill.stages == [
        BillStage.SECOND_READING_AGREED,
        BillStage.THIRD_READING,
    ]


def _add_supply_bill_readings(world: _World) -> None:
    for sitting_day, report_key, stage, is_moving in (
        (1, "first", BillStage.FIRST_READING, False),
        (2, "moved", BillStage.SECOND_READING_ORDER, True),
        (3, "agreed", BillStage.SECOND_READING_AGREED, True),
    ):
        world.add_report(report_key, BudgetReportKind.SUPPLY_BILL, sitting_day)
        world.bill_stage_lines.append(
            BillStageLine(
                id=sitting_day,
                stage=stage,
                printed_text="",
                ordinal=1,
                sprs_report_id=report_key + "#",
            )
        )
        if is_moving:
            world.moving_report_ids.append(report_key + "#")


def test_a_year_with_no_statement_names_the_reading_that_moved_the_speech(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    _add_supply_bill_readings(world)

    reading = _get_budget(world, monkeypatch).statement_in_bill_reading

    assert reading is not None
    assert (reading.report_slug, reading.sitting_date) == (
        "moved",
        date(_YEAR, 3, 2),
    )


def test_a_year_with_a_statement_names_no_bill_reading(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    _add_supply_bill_readings(world)
    world.add_report("statement", BudgetReportKind.STATEMENT, 1)

    assert _get_budget(world, monkeypatch).statement_in_bill_reading is None


def test_a_reading_that_agrees_to_the_second_reading_is_not_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    _add_supply_bill_readings(world)
    world.moving_report_ids.remove("moved#")

    assert _get_budget(world, monkeypatch).statement_in_bill_reading is None


def test_a_reading_with_no_stage_is_not_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("reading", BudgetReportKind.SUPPLY_BILL, 1)
    world.moving_report_ids.append("reading#")

    assert _get_budget(world, monkeypatch).statement_in_bill_reading is None


def test_only_the_neighbouring_years_are_linked(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("this", BudgetReportKind.STATEMENT, 1)
    world.add_report("before", BudgetReportKind.STATEMENT, 1, financial_year=_YEAR - 1)
    world.add_report("later", BudgetReportKind.STATEMENT, 1, financial_year=_YEAR + 2)

    budget = _get_budget(world, monkeypatch)

    assert budget.previous_financial_year == _YEAR - 1
    assert budget.next_financial_year is None


def test_every_year_is_listed_newest_first_without_taken_down_reports(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class _FakeBudgetReport:
        def __init__(self, session: Session):
            pass

        def get_all_financial_years_excluding_report_ids(
            self, excluded_report_ids: list[int]
        ) -> list[int]:
            assert excluded_report_ids == [7]
            return [1956, 1957, 2026]

    monkeypatch.setattr(budget_service, "CRUDBudgetReport", _FakeBudgetReport)
    monkeypatch.setattr(
        budget_service, "get_taken_down_report_ids", lambda session: [7]
    )

    assert budget_service.get_all_budgets(Session()).financial_years == [
        2026,
        1957,
        1956,
    ]


def test_a_year_with_no_rows_is_not_found(monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(BudgetNotFoundException):
        _get_budget(_World(), monkeypatch)


def test_the_takedown_list_reaches_every_query(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.taken_down_report_ids = [7]
    world.add_report("reading", BudgetReportKind.SUPPLY_BILL, 1)

    _get_budget(world, monkeypatch)

    assert world.query_name_to_excluded_report_ids == {
        "reports": [7],
        "lines": [7],
        "neighbouring years": [7],
        "bill stage lines": [7],
    }


def test_the_speech_is_listed_before_the_debate_on_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("debate", BudgetReportKind.STATEMENT_DEBATE, 1, title="DEBATE")
    world.add_report("speech", BudgetReportKind.STATEMENT, 2, title="SPEECH")

    statements = _get_budget(world, monkeypatch).statements

    assert [statement.title for statement in statements] == ["SPEECH", "DEBATE"]


def test_a_total_with_no_figure_is_left_out(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("estimates", BudgetReportKind.ESTIMATES, 1)
    world.add_line(
        "estimates", BudgetLineKind.TOTAL, flag=BudgetLineFlag.NO_FIGURE_PRINTED
    )
    world.add_line(
        "estimates",
        BudgetLineKind.TOTAL,
        side=BudgetSide.DEVELOPMENT,
        amount_printed="$2",
    )

    totals = _get_budget(world, monkeypatch).totals

    assert [total.amount_printed for total in totals] == ["$2"]
