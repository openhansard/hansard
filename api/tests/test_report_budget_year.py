from datetime import datetime
from typing import Optional
from unittest.mock import MagicMock

import pytest
from sqlmodel import Session

from database.budget_report import BudgetReport
from database.report import Report
from enums import BudgetReportKind, ReportType
from services import report as report_service

_REPORT_ID = "report#"
_FINANCIAL_YEAR = 2026


def _get_report(report_type: ReportType, title: str) -> Report:
    return Report(
        id=1,
        volume_number=1,
        parliament_number=1,
        sitting_date=datetime(2026, 2, 12),
        speech_number=1,
        title=title,
        report_id=_REPORT_ID,
        report_type=report_type,
        report_version="1",
    )


def _set_budget_report(
    financial_year: Optional[int], monkeypatch: pytest.MonkeyPatch
) -> list[str]:
    read_report_ids: list[str] = []

    class _FakeBudgetReport:
        def __init__(self, session: Session):
            pass

        def get_by_sprs_report_id(self, sprs_report_id: str) -> Optional[BudgetReport]:
            read_report_ids.append(sprs_report_id)
            if financial_year is None:
                return None
            return BudgetReport(
                id=1,
                financial_year=financial_year,
                kind=BudgetReportKind.SUPPLY_BILL,
                is_on_account=False,
                sprs_report_id=sprs_report_id,
            )

    monkeypatch.setattr(report_service, "CRUDBudgetReport", _FakeBudgetReport)
    return read_report_ids


@pytest.mark.parametrize(
    ("report_type", "title"),
    [
        (ReportType.BUDGET, "ANNUAL BUDGET STATEMENT"),
        (ReportType.BILL, "APPROPRIATION BILL"),
        (ReportType.BILL, "CONSIDERATION OF MORE THAN ONE ITEM OF SUPPLY BILL"),
        (ReportType.BILL_INTRODUCTION, "Supply BIll"),
    ],
)
def test_a_budget_report_or_supply_bill_reading_gives_its_budget_year(
    report_type: ReportType, title: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    read_report_ids = _set_budget_report(_FINANCIAL_YEAR, monkeypatch)

    budget_report = report_service._get_budget_report(
        _get_report(report_type, title), MagicMock()
    )

    assert budget_report is not None
    assert budget_report.financial_year == _FINANCIAL_YEAR
    assert read_report_ids == [_REPORT_ID]


@pytest.mark.parametrize(
    ("report_type", "title"),
    [
        (ReportType.ORAL_ANSWER, "BUDGET FOR PUBLIC HOUSING"),
        (ReportType.MOTION, "SUPPLY BILL"),
        (ReportType.BILL, "PLANNING BILL"),
    ],
)
def test_any_other_report_reads_no_budget_row(
    report_type: ReportType, title: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    read_report_ids = _set_budget_report(_FINANCIAL_YEAR, monkeypatch)

    budget_report = report_service._get_budget_report(
        _get_report(report_type, title), MagicMock()
    )

    assert budget_report is None
    assert read_report_ids == []


def test_a_budget_report_with_no_row_has_no_budget_year(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _set_budget_report(None, monkeypatch)

    budget_report = report_service._get_budget_report(
        _get_report(ReportType.BUDGET, "BUDGET"), MagicMock()
    )

    assert budget_report is None


@pytest.mark.parametrize(
    ("kind", "is_on_account", "head_code", "expected_head_code"),
    [
        (BudgetReportKind.HEAD_DEBATE, False, "V", "V"),
        (BudgetReportKind.HEAD_DEBATE, False, None, None),
        (BudgetReportKind.HEAD_DEBATE, True, "V", None),
        (BudgetReportKind.SUPPLY_BILL, False, "V", None),
    ],
)
def test_only_a_debate_on_a_named_head_gives_a_head_code(
    kind: BudgetReportKind,
    is_on_account: bool,
    head_code: Optional[str],
    expected_head_code: Optional[str],
) -> None:
    budget_report = BudgetReport(
        id=1,
        financial_year=_FINANCIAL_YEAR,
        kind=kind,
        head_code=head_code,
        is_on_account=is_on_account,
        sprs_report_id=_REPORT_ID,
    )

    assert report_service._get_budget_head_code(budget_report) == expected_head_code
