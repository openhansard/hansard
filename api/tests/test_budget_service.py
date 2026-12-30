from datetime import date, datetime
from typing import Optional

import pytest
from sqlmodel import Session

from database.bill_stage_line import BillStageLine
from database.budget_line import BudgetLine
from database.budget_report import BudgetReport
from database.person import Person
from database.report import Report
from database.speech import Speech
from enums import (
    BillStage,
    BudgetLineFlag,
    BudgetLineKind,
    BudgetReportKind,
    BudgetSide,
    ReportType,
    SpeechKind,
)
from exceptions.budget import BudgetNotFoundException
from schemas.budget import GetBudgetHeadResponse, GetBudgetResponse
from services import budget as budget_service

_YEAR = 2000


class _World:
    def __init__(self):
        self.reports: list[Report] = []
        self.budget_reports: list[BudgetReport] = []
        self.budget_lines: list[BudgetLine] = []
        self.bill_stage_lines: list[BillStageLine] = []
        self.speeches: list[Speech] = []
        self.membership_id_to_person: dict[int, Person] = {}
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
        period_printed: Optional[str] = None,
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
                period_printed=period_printed,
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


def _patch_world(world: _World, monkeypatch: pytest.MonkeyPatch) -> None:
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
                and budget_report.id not in excluded_report_ids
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

    class _FakeSpeech:
        def __init__(self, session: Session):
            pass

        def get_all_report_ids_by_report_ids_with_short_transcript_matching(
            self, report_ids: list[int], max_length: int, transcript_pattern: str
        ) -> list[int]:
            return [
                speech.report_id
                for speech in world.speeches
                if speech.report_id in report_ids
                and len(speech.transcript) < max_length
                and "head " in speech.transcript.lower()
            ]

        def get_all_by_report_ids(self, report_ids: list[int]) -> list[Speech]:
            return sorted(
                (speech for speech in world.speeches if speech.report_id in report_ids),
                key=lambda speech: (speech.report_id, speech.ordinal),
            )

    monkeypatch.setattr(budget_service, "CRUDBudgetReport", _FakeBudgetReport)
    monkeypatch.setattr(budget_service, "CRUDBudgetLine", _FakeBudgetLine)
    monkeypatch.setattr(budget_service, "CRUDSpeech", _FakeSpeech)
    monkeypatch.setattr(
        budget_service,
        "get_membership_id_to_person",
        lambda membership_ids, session: world.membership_id_to_person,
    )
    monkeypatch.setattr(budget_service, "CRUDReport", _FakeReport)
    monkeypatch.setattr(budget_service, "CRUDBillStageLine", _FakeBillStageLine)
    monkeypatch.setattr(
        budget_service,
        "get_ministry_pages_by_budget_reports",
        lambda budget_reports, sprs_report_id_to_report, session: [],
    )
    monkeypatch.setattr(
        budget_service,
        "get_taken_down_report_ids",
        lambda session: world.taken_down_report_ids,
    )


def _get_budget(world: _World, monkeypatch: pytest.MonkeyPatch) -> GetBudgetResponse:
    _patch_world(world, monkeypatch)
    return budget_service.get_budget(_YEAR, Session())


def _get_budget_head(
    world: _World,
    monkeypatch: pytest.MonkeyPatch,
    head_code: str,
    financial_year: int = _YEAR,
) -> GetBudgetHeadResponse:
    _patch_world(world, monkeypatch)
    return budget_service.get_budget_head(financial_year, head_code, Session())


def _add_speech(
    world: _World,
    report_key: str,
    ordinal: int,
    kind: SpeechKind,
    transcript: str,
    speaker_label: str = "",
    membership_id: Optional[int] = None,
) -> None:
    report = next(
        report for report in world.reports if report.report_id == report_key + "#"
    )
    world.speeches.append(
        Speech(
            id=len(world.speeches) + 1,
            ordinal=ordinal,
            speaker=speaker_label,
            transcript=transcript,
            kind=kind,
            sitting_date=report.sitting_date,
            report_type=ReportType.BUDGET,
            report_id=report.id,
            speaker_id=membership_id,
        )
    )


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


def test_a_head_page_lists_its_days_subjects_office_holders_and_sums(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report(
        "first", BudgetReportKind.HEAD_DEBATE, 1, body_printed="LAW", head_code="R"
    )
    world.add_report("second", BudgetReportKind.HEAD_DEBATE, 3, head_code="R")
    world.add_report("other", BudgetReportKind.HEAD_DEBATE, 2, head_code="S")
    for side in (BudgetSide.MAIN, BudgetSide.DEVELOPMENT):
        world.add_line(
            "second", BudgetLineKind.HEAD_VOTE, "R", "R", side, amount_printed="$10"
        )
    world.add_line(
        "first",
        BudgetLineKind.HEAD_VOTE,
        "R",
        "R",
        BudgetSide.MAIN,
        amount_printed="$10",
    )
    world.add_line("second", BudgetLineKind.HEAD_VOTE, "S", "S", amount_printed="$99")
    world.membership_id_to_person = {
        70: Person(id=7, canonical_name="Tan Ah Kow"),
        90: Person(id=9, canonical_name="Lim Bee Hua"),
    }
    _add_speech(world, "first", 1, SpeechKind.HEADING, "_Legal aid_")
    _add_speech(world, "first", 2, SpeechKind.SPEECH, "words", "Mr Tan Ah Kow", 70)
    _add_speech(world, "first", 3, SpeechKind.HEADING, "_Our reply_")
    _add_speech(world, "first", 4, SpeechKind.SPEECH, "words", "Ms Lim", 90)
    _add_speech(
        world,
        "second",
        1,
        SpeechKind.SPEECH,
        "words",
        "The Minister for Law (Ms Lim)",
        90,
    )
    _add_speech(world, "second", 2, SpeechKind.HEADING, "_Courts_")
    _add_speech(world, "second", 3, SpeechKind.SPEECH, "words", "An hon. Member")
    _add_speech(world, "second", 4, SpeechKind.SPEECH, "words", "Mr Deputy Speaker")
    _add_speech(world, "second", 5, SpeechKind.SPEECH, "words", "Mr Poh")
    _add_speech(world, "second", 6, SpeechKind.SPEECH, "words", "Mr Tan Ah Kow", 70)
    _add_speech(
        world,
        "other",
        1,
        SpeechKind.SPEECH,
        "words",
        "The Prime Minister",
    )

    budget_head = _get_budget_head(world, monkeypatch, "r")

    assert budget_head.model_dump(mode="json") == {
        "financial_year": _YEAR,
        "head_code": "R",
        "head_printed": "R",
        "body_printed": "LAW",
        "ministries": [],
        "debates": [
            {"report_slug": "first", "sitting_date": "2000-03-01"},
            {"report_slug": "second", "sitting_date": "2000-03-03"},
        ],
        "subject_raisers": [],
        "office_holders": [
            {
                "person_id": 9,
                "person_slug": "lim-bee-hua",
                "name": "Lim Bee Hua",
                "office_printed": "Minister for Law",
            }
        ],
        "members": [
            {"person_id": 7, "person_slug": "tan-ah-kow", "name": "Tan Ah Kow"},
            {"person_id": None, "person_slug": "", "name": "Mr Poh"},
        ],
        "votes": [
            {
                "side": "MAIN",
                "amount_printed": "$10",
                "head_printed": None,
                "is_figure_misprinted": False,
            },
            {
                "side": "DEVELOPMENT",
                "amount_printed": "$10",
                "head_printed": None,
                "is_figure_misprinted": False,
            },
        ],
    }


def test_a_head_page_links_each_subject_to_its_heading(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("debate", BudgetReportKind.HEAD_DEBATE, 1, head_code="R")
    world.budget_reports[0].financial_year = 2004
    world.membership_id_to_person = {70: Person(id=7, canonical_name="Tan Ah Kow")}
    _add_speech(world, "debate", 1, SpeechKind.HEADING, "_Legal aid_")
    _add_speech(world, "debate", 2, SpeechKind.SPEECH, "words", "Mr Tan", 70)
    _add_speech(world, "debate", 3, SpeechKind.HEADING, "_Courts_")
    _add_speech(world, "debate", 4, SpeechKind.SPEECH, "words", "An hon. Member")

    budget_head = _get_budget_head(world, monkeypatch, "R", 2004)

    assert [raiser.model_dump() for raiser in budget_head.subject_raisers] == [
        {
            "person_id": 7,
            "person_slug": "tan-ah-kow",
            "name": "Tan Ah Kow",
            "subjects": [
                {
                    "title": "Legal aid",
                    "report_slug": "debate",
                    "speech_ordinal": 1,
                    "anchor": "legal aid",
                }
            ],
        },
        {
            "person_id": None,
            "person_slug": "",
            "name": "An hon. Member",
            "subjects": [
                {
                    "title": "Courts",
                    "report_slug": "debate",
                    "speech_ordinal": 3,
                    "anchor": "courts",
                }
            ],
        },
    ]


def test_a_head_page_keeps_each_lists_figures_apart(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    _add_head_debate(world, "early-13", 1, "13", "D13", BudgetSide.DEVELOPMENT)
    world.add_report("statement", BudgetReportKind.STATEMENT, 2)
    world.add_report("block", BudgetReportKind.HEADS_TOGETHER, 3)
    for report_key, head_printed, side, amount_printed in (
        ("early-13", "D13", BudgetSide.DEVELOPMENT, "$1"),
        ("block", "13", None, "$2"),
    ):
        world.add_line(
            report_key,
            BudgetLineKind.HEAD_VOTE,
            head_printed,
            "13",
            side,
            amount_printed=amount_printed,
        )

    budget_head = _get_budget_head(world, monkeypatch, "13")

    assert [vote.amount_printed for vote in budget_head.votes] == ["$1"]
    assert budget_head.head_printed == "D13"


def test_a_head_page_has_a_figure_printed_in_another_report(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("debate", BudgetReportKind.HEAD_DEBATE, 1, head_code="26")
    world.add_report("block", BudgetReportKind.HEADS_TOGETHER, 2)
    world.add_line("block", BudgetLineKind.HEAD_VOTE, "26", "26", amount_printed="$5")

    budget_head = _get_budget_head(world, monkeypatch, "26")

    assert [vote.amount_printed for vote in budget_head.votes] == ["$5"]


@pytest.mark.parametrize(
    ("flag", "head_printed"),
    [
        (BudgetLineFlag.WRONG_HEAD, "Y"),
        (BudgetLineFlag.HEAD_NUMBER_MISPRINTED, "Y"),
        (BudgetLineFlag.FIGURE_MISPRINTED, None),
    ],
)
def test_a_sum_printed_under_another_head_number_names_it(
    monkeypatch: pytest.MonkeyPatch,
    flag: BudgetLineFlag,
    head_printed: Optional[str],
) -> None:
    world = _World()
    world.add_report("debate", BudgetReportKind.HEAD_DEBATE, 1, head_code="O")
    world.add_line(
        "debate",
        BudgetLineKind.HEAD_VOTE,
        "Y",
        "O",
        amount_printed="$5",
        flag=flag,
    )

    budget_head = _get_budget_head(world, monkeypatch, "O")

    assert [vote.head_printed for vote in budget_head.votes] == [head_printed]


def test_a_taken_down_report_leaves_the_head_page(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("kept", BudgetReportKind.HEAD_DEBATE, 1, head_code="R")
    world.add_report("taken-down", BudgetReportKind.HEAD_DEBATE, 2, head_code="R")
    world.taken_down_report_ids = [2]

    budget_head = _get_budget_head(world, monkeypatch, "R")

    assert [debate.report_slug for debate in budget_head.debates] == ["kept"]


@pytest.mark.parametrize("head_code", ["B", "V", "Z"])
def test_a_head_with_no_debate_of_its_own_is_not_found(
    monkeypatch: pytest.MonkeyPatch, head_code: str
) -> None:
    world = _World()
    world.add_report("block", BudgetReportKind.HEADS_TOGETHER, 1)
    world.add_line("block", BudgetLineKind.HEAD_IN_BLOCK, "B", "B")
    world.add_report(
        "account",
        BudgetReportKind.HEAD_DEBATE,
        2,
        head_code="V",
        is_on_account=True,
    )

    with pytest.raises(BudgetNotFoundException):
        _get_budget_head(world, monkeypatch, head_code)


def _get_run_on_world() -> _World:
    world = _World()
    world.add_report("environment", BudgetReportKind.HEAD_DEBATE, 1, head_code="L")
    world.add_report("defence", BudgetReportKind.HEAD_DEBATE, 2, head_code="J")
    for budget_report in world.budget_reports:
        budget_report.financial_year = 2008
    _add_speech(world, "environment", 1, SpeechKind.HEADING, "_Water_")
    _add_speech(world, "environment", 2, SpeechKind.SPEECH, "words", "Mr Tan")
    _add_speech(world, "defence", 1, SpeechKind.HEADING, "_Ships_")
    _add_speech(world, "defence", 2, SpeechKind.SPEECH, "words", "Mr Lim")
    _add_speech(
        world,
        "defence",
        3,
        SpeechKind.SPEECH,
        "words",
        "The Minister for Defence",
    )
    _add_speech(world, "defence", 4, SpeechKind.HEADING, "_Head L - Environment_")
    _add_speech(
        world,
        "defence",
        5,
        SpeechKind.SPEECH,
        "That the total sum to be allocated for Head L be reduced by $100.",
        "Mr Ong",
    )
    _add_speech(world, "defence", 6, SpeechKind.HEADING, "_Parks_")
    _add_speech(world, "defence", 7, SpeechKind.SPEECH, "words", "Mr Goh")
    _add_speech(
        world,
        "defence",
        8,
        SpeechKind.SPEECH,
        "words",
        "The Minister of State for the Environment",
    )
    return world


@pytest.mark.parametrize(
    ("head_code", "debates", "names", "office_holders"),
    [
        (
            "L",
            ["environment"],
            ["Mr Tan", "Mr Goh"],
            ["The Minister of State for the Environment"],
        ),
        ("J", ["defence"], ["Mr Lim"], ["The Minister for Defence"]),
    ],
)
def test_a_report_that_runs_on_gives_its_rows_to_the_head_they_are_about(
    monkeypatch: pytest.MonkeyPatch,
    head_code: str,
    debates: list[str],
    names: list[str],
    office_holders: list[str],
) -> None:
    budget_head = _get_budget_head(_get_run_on_world(), monkeypatch, head_code, 2008)

    assert [debate.report_slug for debate in budget_head.debates] == debates
    assert [raiser.name for raiser in budget_head.subject_raisers] == names
    assert [holder.name for holder in budget_head.office_holders] == office_holders
    assert budget_head.members == []
    assert budget_head.votes == []


# NOTE: Defence's report is made the earlier one, so the rows it gives Environment come first in the record
@pytest.mark.parametrize(
    ("head_code", "members"), [("L", ["Mr Ong", "Mr Goh", "Mr Tan"]), ("J", ["Mr Lim"])]
)
def test_a_report_that_runs_on_gives_each_head_its_own_speakers(
    monkeypatch: pytest.MonkeyPatch, head_code: str, members: list[str]
) -> None:
    world = _get_run_on_world()
    world.budget_reports.reverse()
    for budget_report in world.budget_reports:
        budget_report.financial_year = 1971

    budget_head = _get_budget_head(world, monkeypatch, head_code, 1971)

    assert [member.name for member in budget_head.members] == members


def test_a_taken_down_report_that_runs_on_leaves_the_other_heads_page(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _get_run_on_world()
    world.taken_down_report_ids = [2]

    budget_head = _get_budget_head(world, monkeypatch, "L", 2008)

    assert [raiser.name for raiser in budget_head.subject_raisers] == ["Mr Tan"]
    assert budget_head.office_holders == []


def test_a_head_that_is_taken_down_keeps_its_rows_off_the_head_that_ran_into_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _get_run_on_world()
    world.taken_down_report_ids = [1]

    budget_head = _get_budget_head(world, monkeypatch, "J", 2008)

    assert [raiser.name for raiser in budget_head.subject_raisers] == ["Mr Lim"]
    assert [holder.name for holder in budget_head.office_holders] == [
        "The Minister for Defence"
    ]


# NOTE: the shape of 1963, Head 8: the Development Estimates were withdrawn on the day of their debate, so only the Main figure is stored
def test_a_number_in_both_lists_has_only_the_figure_that_is_stored(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = _World()
    world.add_report("statement", BudgetReportKind.STATEMENT, 3)
    for report_key, sitting_day in (("development", 1), ("main", 4)):
        world.add_report(
            report_key, BudgetReportKind.HEAD_DEBATE, sitting_day, head_code="8"
        )
    world.add_report("estimates", BudgetReportKind.HEAD_DEBATE, 2, head_code="9")
    world.add_line(
        "estimates",
        BudgetLineKind.HEAD_VOTE,
        "9",
        "9",
        BudgetSide.DEVELOPMENT,
        amount_printed="$7",
    )
    world.add_line(
        "main",
        BudgetLineKind.HEAD_VOTE,
        "8",
        "8",
        BudgetSide.MAIN,
        amount_printed="$586,210",
    )

    budget_head = _get_budget_head(world, monkeypatch, "8")

    assert [debate.report_slug for debate in budget_head.debates] == [
        "development",
        "main",
    ]
    assert [(vote.side, vote.amount_printed) for vote in budget_head.votes] == [
        (BudgetSide.MAIN, "$586,210")
    ]


def test_only_a_misprinted_figure_is_marked(monkeypatch: pytest.MonkeyPatch) -> None:
    world = _World()
    world.add_report("debate", BudgetReportKind.HEAD_DEBATE, 1, head_code="R")
    for amount_printed, flag in (
        ("$1", None),
        ("$2.000", BudgetLineFlag.FIGURE_MISPRINTED),
        ("$3", BudgetLineFlag.NO_DOLLAR_SIGN),
    ):
        world.add_line(
            "debate",
            BudgetLineKind.HEAD_VOTE,
            "R",
            "R",
            amount_printed=amount_printed,
            flag=flag,
        )

    budget_head = _get_budget_head(world, monkeypatch, "R")

    assert [vote.is_figure_misprinted for vote in budget_head.votes] == [
        False,
        True,
        False,
    ]


@pytest.mark.parametrize(
    ("line_period_printed", "period_printed"),
    [("the line's period", "the line's period"), (None, "the report's period")],
)
def test_a_reports_period_is_read_only_where_no_line_prints_one(
    monkeypatch: pytest.MonkeyPatch,
    line_period_printed: Optional[str],
    period_printed: str,
) -> None:
    world = _World()
    world.add_report(
        "estimates",
        BudgetReportKind.ESTIMATES,
        1,
        period_printed="the report's period",
    )
    world.add_report("debate", BudgetReportKind.HEAD_DEBATE, 2, head_code="R")
    world.add_line(
        "debate",
        BudgetLineKind.HEAD_VOTE,
        "R",
        "R",
        period_printed=line_period_printed,
    )

    budget = _get_budget(world, monkeypatch)

    assert budget.period_printed == period_printed
