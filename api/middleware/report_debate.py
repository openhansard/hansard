from datetime import datetime
from typing import Optional

from sqlmodel import Session

from crud.report import CRUDReport
from crud.report_link import CRUDReportLink
from database.report import Report
from enums import ReportLinkType
from middleware.takedown import is_report_slug_taken_down
from settings import settings
from utils.report_debate import (
    DEBATE_REPORT_TYPES,
    get_debate_title_key,
    is_debate_report,
)


def _is_debate_report_shown(report: Report) -> bool:
    return is_debate_report(
        report.report_type, report.title
    ) and not is_report_slug_taken_down(report.report_id)


def _get_new_debate_reports(report_ids: list[str], session: Session) -> list[Report]:
    if not report_ids:
        return []
    return [
        report
        for report in CRUDReport(session).get_all_by_report_ids(report_ids)
        if _is_debate_report_shown(report)
    ]


def _get_day_to_debate_reports(
    sitting_dates: list[datetime], session: Session
) -> dict[datetime, list[Report]]:
    if not sitting_dates:
        return {}
    day_to_reports: dict[datetime, list[Report]] = {
        sitting_date: [] for sitting_date in sitting_dates
    }
    for report in CRUDReport(session).get_all_by_sitting_dates_and_report_types(
        sitting_dates, DEBATE_REPORT_TYPES
    ):
        if _is_debate_report_shown(report):
            day_to_reports[report.sitting_date].append(report)
    return day_to_reports


def _get_same_day_reports(
    report_id_to_member: dict[str, Report],
    day_to_reports: dict[datetime, list[Report]],
) -> list[Report]:
    sitting_date_and_title_keys = {
        (member.sitting_date, get_debate_title_key(member.title))
        for member in report_id_to_member.values()
    }
    return [
        day_report
        for sitting_date, day_reports in day_to_reports.items()
        for day_report in day_reports
        if day_report.report_id not in report_id_to_member
        and (sitting_date, get_debate_title_key(day_report.title))
        in sitting_date_and_title_keys
    ]


def get_report_debate_reports(
    report: Report, sitting_reports: list[Report], session: Session
) -> Optional[list[Report]]:
    if not settings.is_report_link_endpoints_enabled:
        return None
    if not is_debate_report(report.report_type, report.title):
        return None
    day_to_reports = {
        report.sitting_date: [
            sitting_report
            for sitting_report in sitting_reports
            if is_debate_report(sitting_report.report_type, sitting_report.title)
        ]
    }
    report_title_key = get_debate_title_key(report.title)
    report_id_to_member = {
        sitting_report.report_id: sitting_report
        for sitting_report in day_to_reports[report.sitting_date]
        if get_debate_title_key(sitting_report.title) == report_title_key
    }
    reports_to_follow = list(report_id_to_member.values())
    is_linked = False
    while reports_to_follow:
        report_links = CRUDReportLink(
            session
        ).get_all_by_source_or_target_report_ids_and_link_type(
            [report_to_follow.report_id for report_to_follow in reports_to_follow],
            ReportLinkType.CONTINUATION,
        )
        new_members = _get_new_debate_reports(
            sorted(
                {
                    report_id
                    for report_link in report_links
                    for report_id in (
                        report_link.source_report_id,
                        report_link.target_report_id,
                    )
                }
                - set(report_id_to_member)
            ),
            session,
        )
        report_id_to_member.update(
            {new_member.report_id: new_member for new_member in new_members}
        )
        is_linked = is_linked or any(
            report_link.source_report_id in report_id_to_member
            and report_link.target_report_id in report_id_to_member
            for report_link in report_links
        )
        day_to_reports.update(
            _get_day_to_debate_reports(
                sorted(
                    {new_member.sitting_date for new_member in new_members}
                    - set(day_to_reports)
                ),
                session,
            )
        )
        same_day_reports = _get_same_day_reports(report_id_to_member, day_to_reports)
        report_id_to_member.update(
            {same_day.report_id: same_day for same_day in same_day_reports}
        )
        reports_to_follow = [*new_members, *same_day_reports]
    if not is_linked:
        return None
    return [
        day_report
        for sitting_date in sorted(day_to_reports)
        for day_report in day_to_reports[sitting_date]
        if day_report.report_id in report_id_to_member
    ]
