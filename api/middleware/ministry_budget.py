import re
from typing import Optional

from sqlmodel import Session

from crud.budget_report import CRUDBudgetReport
from crud.report import CRUDReport
from database.budget_report import BudgetReport
from database.report import Report
from enums import BudgetReportKind
from middleware.budget_head_ministry import (
    BudgetHeadMinistry,
    get_budget_head_to_budget_head_ministry,
)
from middleware.ministry_page import (
    MinistryPage,
    MinistryPageKind,
    MinistryPageReading,
    get_ministry_page_by_name_and_date,
    get_ministry_page_reading,
)
from middleware.takedown import get_taken_down_report_ids
from schemas.budget import BudgetDebateData
from schemas.office import MinistryBudgetHeadData
from utils.ministry_slug import get_ministry_slug
from utils.report_slug import get_report_id_candidates, get_report_slug

# NOTE: from this year the heading of every ministry's head matches a ministry page. Before it, the estimates split one ministry over heads named for its departments and joined ministries under one name, so a hand-kept table gives each head's ministry
_FIRST_FINANCIAL_YEAR_MATCHED_BY_NAME = 1977
# NOTE: a joined ministry's debates go on the page of each ministry in its name (Royce, 26 December 2026). Interior and Defence was split into Home Affairs and Defence in August 1970
_JOINED_MINISTRY_NAME_TO_MINISTRY_NAMES = {
    "Culture and Social Affairs": ("Culture", "Social Affairs"),
    "Health and Law": ("Health", "Law"),
    "Interior and Defence": ("Defence", "Home Affairs"),
    "Labour and Law": ("Labour and Law", "Law"),
    "Law and National Development": ("Law", "National Development"),
}
_MINISTRY_PREFIX = re.compile(r"^ministry\s+of\s+(the\s+)?", re.IGNORECASE)
_NO_TEXT = ""

_cached_ministry_page_slug_to_budget_heads: Optional[
    dict[str, list[MinistryBudgetHeadData]]
] = None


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


def _get_ministry_names_in_table(
    budget_head_ministry: Optional[BudgetHeadMinistry],
) -> tuple[str, ...]:
    if budget_head_ministry is None:
        return ()
    return _JOINED_MINISTRY_NAME_TO_MINISTRY_NAMES.get(
        budget_head_ministry.ministry_name, (budget_head_ministry.ministry_name,)
    )


def _get_ministry_names_in_heading(
    body_printed: Optional[str], name_slug_to_ministry_name: dict[str, str]
) -> tuple[str, ...]:
    if body_printed is None:
        return ()
    ministry_name = name_slug_to_ministry_name.get(
        get_ministry_slug(_MINISTRY_PREFIX.sub(_NO_TEXT, body_printed.strip()))
    )
    if ministry_name is None:
        return ()
    return (ministry_name,)


def _get_ministry_names(
    budget_head: MinistryBudgetHeadData,
    budget_head_ministry: Optional[BudgetHeadMinistry],
    name_slug_to_ministry_name: dict[str, str],
) -> tuple[str, ...]:
    if budget_head.financial_year < _FIRST_FINANCIAL_YEAR_MATCHED_BY_NAME:
        return _get_ministry_names_in_table(budget_head_ministry)
    return _get_ministry_names_in_heading(
        budget_head.body_printed, name_slug_to_ministry_name
    )


def _get_joined_ministry_name(
    budget_head_ministry: Optional[BudgetHeadMinistry],
) -> Optional[str]:
    if (
        budget_head_ministry is None
        or budget_head_ministry.ministry_name
        not in _JOINED_MINISTRY_NAME_TO_MINISTRY_NAMES
    ):
        return None
    return budget_head_ministry.ministry_name


def _get_ministry_budget_head_data(
    budget_reports: list[BudgetReport],
    budget_head_ministry: Optional[BudgetHeadMinistry],
    sprs_report_id_to_report: dict[str, Report],
) -> MinistryBudgetHeadData:
    return MinistryBudgetHeadData(
        financial_year=budget_reports[0].financial_year,
        head_code=budget_reports[0].head_code,
        body_printed=_get_body_printed(budget_reports),
        side=None if budget_head_ministry is None else budget_head_ministry.side,
        joined_ministry_name=_get_joined_ministry_name(budget_head_ministry),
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


def _get_budget_head_ministry_pages(
    budget_head: MinistryBudgetHeadData,
    budget_head_ministry: Optional[BudgetHeadMinistry],
    name_slug_to_ministry_name: dict[str, str],
    ministry_page_reading: MinistryPageReading,
) -> list[MinistryPage]:
    # NOTE: the date decides between two ministries that held one name, as Communications and Information was Transport's name in 1990 and Digital Development and Information's from 2012
    return [
        get_ministry_page_by_name_and_date(
            ministry_page_reading, ministry_name, budget_head.debates[0].sitting_date
        )
        for ministry_name in _get_ministry_names(
            budget_head, budget_head_ministry, name_slug_to_ministry_name
        )
    ]


# NOTE: the ministry pages that list this head's debates, so the head's page and the ministry's page link to each other
def get_ministry_pages_by_budget_reports(
    budget_reports: list[BudgetReport],
    sprs_report_id_to_report: dict[str, Report],
    session: Session,
) -> list[MinistryPage]:
    ministry_page_reading = get_ministry_page_reading(session)
    name_slug_to_ministry_name = _get_name_slug_to_ministry_name(ministry_page_reading)
    budget_head_to_budget_head_ministry = get_budget_head_to_budget_head_ministry()
    return [
        ministry_page
        for head, head_budget_reports in _get_head_to_budget_reports(
            budget_reports
        ).items()
        for ministry_page in _get_budget_head_ministry_pages(
            _get_ministry_budget_head_data(
                head_budget_reports,
                budget_head_to_budget_head_ministry.get(head),
                sprs_report_id_to_report,
            ),
            budget_head_to_budget_head_ministry.get(head),
            name_slug_to_ministry_name,
            ministry_page_reading,
        )
    ]


def _get_uncached_ministry_page_slug_to_budget_heads(
    ministry_page_reading: MinistryPageReading, session: Session
) -> dict[str, list[MinistryBudgetHeadData]]:
    # NOTE: a vote on account is left out, as on a head's own page
    budget_reports = CRUDBudgetReport(
        session
    ).get_all_by_kind_and_is_on_account_excluding_report_ids(
        BudgetReportKind.HEAD_DEBATE, False, get_taken_down_report_ids(session)
    )
    sprs_report_id_to_report = {
        report.report_id: report
        for report in CRUDReport(session).get_all_by_report_ids(
            [budget_report.sprs_report_id for budget_report in budget_reports]
        )
    }
    name_slug_to_ministry_name = _get_name_slug_to_ministry_name(ministry_page_reading)
    budget_head_to_budget_head_ministry = get_budget_head_to_budget_head_ministry()
    ministry_page_slug_to_budget_heads: dict[str, list[MinistryBudgetHeadData]] = {}
    for head, head_budget_reports in _get_head_to_budget_reports(
        budget_reports
    ).items():
        budget_head_ministry = budget_head_to_budget_head_ministry.get(head)
        budget_head = _get_ministry_budget_head_data(
            head_budget_reports, budget_head_ministry, sprs_report_id_to_report
        )
        for ministry_page in _get_budget_head_ministry_pages(
            budget_head,
            budget_head_ministry,
            name_slug_to_ministry_name,
            ministry_page_reading,
        ):
            ministry_page_slug_to_budget_heads.setdefault(
                ministry_page.slug, []
            ).append(budget_head)
    return ministry_page_slug_to_budget_heads


def fill_ministry_budget_heads_cache(
    ministry_page_reading: MinistryPageReading, session: Session
) -> None:
    global _cached_ministry_page_slug_to_budget_heads
    _cached_ministry_page_slug_to_budget_heads = (
        _get_uncached_ministry_page_slug_to_budget_heads(ministry_page_reading, session)
    )


def get_ministry_page_slug_to_budget_heads(
    ministry_page_reading: MinistryPageReading, session: Session
) -> dict[str, list[MinistryBudgetHeadData]]:
    global _cached_ministry_page_slug_to_budget_heads
    cached_ministry_page_slug_to_budget_heads = (
        _cached_ministry_page_slug_to_budget_heads
    )
    if cached_ministry_page_slug_to_budget_heads is not None:
        return cached_ministry_page_slug_to_budget_heads
    uncached_ministry_page_slug_to_budget_heads = (
        _get_uncached_ministry_page_slug_to_budget_heads(ministry_page_reading, session)
    )
    _cached_ministry_page_slug_to_budget_heads = (
        uncached_ministry_page_slug_to_budget_heads
    )
    return uncached_ministry_page_slug_to_budget_heads


# NOTE: the debates the ministry page's Budget debates tab lists
def get_ministry_budget_report_ids(
    ministry_page: MinistryPage,
    ministry_page_reading: MinistryPageReading,
    session: Session,
) -> list[int]:
    budget_heads = get_ministry_page_slug_to_budget_heads(
        ministry_page_reading, session
    ).get(ministry_page.slug, [])
    return CRUDReport(session).get_all_ids_by_report_ids(
        [
            report_id
            for budget_head in budget_heads
            for debate in budget_head.debates
            for report_id in get_report_id_candidates(debate.report_slug)
        ]
    )
