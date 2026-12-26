import re
from datetime import date
from typing import Optional

from sqlmodel import Session

from crud.budget_report import CRUDBudgetReport
from crud.report import CRUDReport
from database.budget_report import BudgetReport
from database.report import Report
from enums import BudgetReportKind
from middleware.ministry_page import (
    MinistryPageKind,
    MinistryPageReading,
    get_ministry_page_by_name_and_date,
)
from middleware.takedown import get_taken_down_report_ids
from schemas.budget import BudgetDebateData
from schemas.office import MinistryBudgetHeadData
from utils.ministry_slug import get_ministry_slug
from utils.report_slug import get_report_slug

# NOTE: from this year the heading of every ministry's head matches a ministry page. The estimates to 1975 split one ministry over heads named for its departments, so a list of the heads that name it would leave most of its debates out
_MIN_FINANCIAL_YEAR = 1990
_MINISTRY_PREFIX = re.compile(r"^ministry\s+of\s+(the\s+)?", re.IGNORECASE)
_NO_TEXT = ""


def _get_name_slug_to_ministry_name(
    ministry_page_reading: MinistryPageReading,
) -> dict[str, str]:
    return {
        get_ministry_slug(part.name): part.name
        for ministry_page in ministry_page_reading.ministry_pages
        if ministry_page.kind == MinistryPageKind.MINISTRY
        for part in ministry_page.parts
    }


def _get_head_to_budget_reports(
    budget_reports: list[BudgetReport],
) -> dict[tuple[int, str], list[BudgetReport]]:
    head_to_budget_reports: dict[tuple[int, str], list[BudgetReport]] = {}
    for budget_report in budget_reports:
        # NOTE: a debate with no head number is its own row, as on the year's page
        head = (
            budget_report.financial_year,
            budget_report.head_code or budget_report.sprs_report_id,
        )
        head_to_budget_reports.setdefault(head, []).append(budget_report)
    return head_to_budget_reports


def _get_body_printed(budget_reports: list[BudgetReport]) -> Optional[str]:
    return next(
        (
            budget_report.body_printed
            for budget_report in budget_reports
            if budget_report.body_printed is not None
        ),
        None,
    )


# NOTE: the date decides between two ministries that held one name, as Communications and Information was Transport's name in 1990 and Digital Development and Information's from 2012
def _get_ministry_page_slug(
    body_printed: Optional[str],
    sitting_date: date,
    name_slug_to_ministry_name: dict[str, str],
    ministry_page_reading: MinistryPageReading,
) -> Optional[str]:
    if body_printed is None:
        return None
    ministry_name = name_slug_to_ministry_name.get(
        get_ministry_slug(_MINISTRY_PREFIX.sub(_NO_TEXT, body_printed.strip()))
    )
    if ministry_name is None:
        return None
    return get_ministry_page_by_name_and_date(
        ministry_page_reading, ministry_name, sitting_date
    ).slug


def _get_ministry_budget_head_data(
    budget_reports: list[BudgetReport], sprs_report_id_to_report: dict[str, Report]
) -> MinistryBudgetHeadData:
    return MinistryBudgetHeadData(
        financial_year=budget_reports[0].financial_year,
        head_code=budget_reports[0].head_code,
        debates=[
            BudgetDebateData(
                report_slug=get_report_slug(budget_report.sprs_report_id),
                sitting_date=sprs_report_id_to_report[
                    budget_report.sprs_report_id
                ].sitting_date.date(),
            )
            for budget_report in budget_reports
        ],
    )


def get_ministry_page_slug_to_budget_heads(
    ministry_page_reading: MinistryPageReading, session: Session
) -> dict[str, list[MinistryBudgetHeadData]]:
    # NOTE: a vote on account is left out, as on a head's own page
    budget_reports = CRUDBudgetReport(
        session
    ).get_all_by_kind_and_is_on_account_and_min_financial_year_excluding_report_ids(
        BudgetReportKind.HEAD_DEBATE,
        False,
        _MIN_FINANCIAL_YEAR,
        get_taken_down_report_ids(session),
    )
    sprs_report_id_to_report = {
        report.report_id: report
        for report in CRUDReport(session).get_all_by_report_ids(
            [budget_report.sprs_report_id for budget_report in budget_reports]
        )
    }
    name_slug_to_ministry_name = _get_name_slug_to_ministry_name(ministry_page_reading)
    ministry_page_slug_to_budget_heads: dict[str, list[MinistryBudgetHeadData]] = {}
    for head_budget_reports in _get_head_to_budget_reports(budget_reports).values():
        budget_head = _get_ministry_budget_head_data(
            head_budget_reports, sprs_report_id_to_report
        )
        ministry_page_slug = _get_ministry_page_slug(
            _get_body_printed(head_budget_reports),
            budget_head.debates[0].sitting_date,
            name_slug_to_ministry_name,
            ministry_page_reading,
        )
        if ministry_page_slug is None:
            continue
        ministry_page_slug_to_budget_heads.setdefault(ministry_page_slug, []).append(
            budget_head
        )
    return ministry_page_slug_to_budget_heads
