from dataclasses import dataclass
from typing import Optional

from sqlmodel import Session

from crud.report import CRUDReport
from crud.report_link import CRUDReportLink
from database.report import Report
from database.report_link import ReportLink
from enums import ReportLinkRelation, ReportLinkType
from middleware.takedown import is_report_slug_taken_down
from schemas.report_link import ReportLinkLineData
from settings import settings
from utils.report_link import get_report_link_relation, is_parliamentary_question
from utils.report_slug import get_report_slug

_LINE_RELATION_ORDER = (
    ReportLinkRelation.REFERS_TO,
    ReportLinkRelation.CORRECTED_BY,
    ReportLinkRelation.CORRECTS,
)


@dataclass
class LinkedReport:
    relation: ReportLinkRelation
    report_link: ReportLink
    report: Report
    cited_report: Optional[Report]


def get_ordering_report(linked_report: LinkedReport) -> Report:
    if linked_report.cited_report is None:
        return linked_report.report
    return linked_report.cited_report


def _get_other_report_id(report_link: ReportLink, viewed_report_id: str) -> str:
    if report_link.source_report_id == viewed_report_id:
        return report_link.target_report_id
    return report_link.source_report_id


def _get_viewed_report_links(
    report_id: str,
    printed_report_links: list[ReportLink],
    incoming_correction_links: list[ReportLink],
) -> list[ReportLink]:
    viewed_printed_links = [
        report_link
        for report_link in printed_report_links
        if report_link.source_report_id == report_id
    ]
    corrected_report_ids = {
        report_link.target_report_id
        for report_link in viewed_printed_links
        if report_link.link_type == ReportLinkType.CORRECTION
    }
    viewed_incoming_links = [
        report_link
        for report_link in incoming_correction_links
        if report_link.target_report_id == report_id
        and report_link.source_report_id not in corrected_report_ids
    ]
    return [
        report_link
        for report_link in viewed_printed_links + viewed_incoming_links
        if not is_report_slug_taken_down(_get_other_report_id(report_link, report_id))
    ]


def _get_cited_report_id_to_correction_links(
    cited_report_ids: list[str], session: Session
) -> dict[str, list[ReportLink]]:
    if not cited_report_ids:
        return {}
    printed_correction_links = CRUDReportLink(
        session
    ).get_all_by_source_report_ids_and_link_type(
        cited_report_ids, ReportLinkType.CORRECTION
    )
    incoming_correction_links = CRUDReportLink(
        session
    ).get_all_by_target_report_ids_and_link_type(
        cited_report_ids, ReportLinkType.CORRECTION
    )
    return {
        cited_report_id: _get_viewed_report_links(
            cited_report_id, printed_correction_links, incoming_correction_links
        )
        for cited_report_id in cited_report_ids
    }


def _get_link_relation(
    report_link: ReportLink,
    viewed_report_id: str,
    report_id_to_report: dict[str, Report],
) -> Optional[ReportLinkRelation]:
    return get_report_link_relation(
        report_link.link_type,
        viewed_report_id,
        report_id_to_report[report_link.source_report_id],
        report_id_to_report[report_link.target_report_id],
    )


def _get_linked_reports(
    report_id: str,
    viewed_links: list[ReportLink],
    cited_report_ids: list[str],
    cited_report_id_to_correction_links: dict[str, list[ReportLink]],
    report_id_to_report: dict[str, Report],
) -> list[LinkedReport]:
    linked_reports = [
        LinkedReport(
            relation,
            report_link,
            report_id_to_report[_get_other_report_id(report_link, report_id)],
            cited_report=None,
        )
        for report_link in viewed_links
        if (relation := _get_link_relation(report_link, report_id, report_id_to_report))
        is not None
    ]
    cited_report_correction_links = {
        _get_other_report_id(report_link, cited_report_id): LinkedReport(
            ReportLinkRelation.REFERS_TO_CORRECTED_BY,
            report_link,
            report_id_to_report[_get_other_report_id(report_link, cited_report_id)],
            cited_report=report_id_to_report[cited_report_id],
        )
        for cited_report_id in cited_report_ids
        for report_link in cited_report_id_to_correction_links[cited_report_id]
        if _get_link_relation(report_link, cited_report_id, report_id_to_report)
        == ReportLinkRelation.CORRECTED_BY
    }
    return linked_reports + list(cited_report_correction_links.values())


def get_report_id_to_linked_reports(
    reports: list[Report], session: Session
) -> dict[str, list[LinkedReport]]:
    report_ids = [report.report_id for report in reports]
    printed_report_links = CRUDReportLink(session).get_all_by_source_report_ids(
        report_ids
    )
    incoming_correction_links = CRUDReportLink(
        session
    ).get_all_by_target_report_ids_and_link_type(report_ids, ReportLinkType.CORRECTION)
    report_id_to_viewed_links = {
        report_id: _get_viewed_report_links(
            report_id, printed_report_links, incoming_correction_links
        )
        for report_id in report_ids
    }
    report_id_to_cited_report_ids = {
        report.report_id: [
            report_link.target_report_id
            for report_link in report_id_to_viewed_links[report.report_id]
            if report_link.link_type == ReportLinkType.REPLY
        ]
        for report in reports
        if is_parliamentary_question(report.report_type)
    }
    cited_report_id_to_correction_links = _get_cited_report_id_to_correction_links(
        sorted(
            {
                cited_report_id
                for cited_report_ids in report_id_to_cited_report_ids.values()
                for cited_report_id in cited_report_ids
            }
        ),
        session,
    )
    other_report_ids = {
        *(
            _get_other_report_id(report_link, report_id)
            for report_id, viewed_links in report_id_to_viewed_links.items()
            for report_link in viewed_links
        ),
        *(
            _get_other_report_id(report_link, cited_report_id)
            for cited_report_id, correction_links in cited_report_id_to_correction_links.items()
            for report_link in correction_links
        ),
        *cited_report_id_to_correction_links,
    } - set(report_ids)
    report_id_to_report = {
        report.report_id: report
        for report in [
            *reports,
            *CRUDReport(session).get_all_by_report_ids(sorted(other_report_ids)),
        ]
    }
    return {
        report_id: _get_linked_reports(
            report_id,
            report_id_to_viewed_links[report_id],
            report_id_to_cited_report_ids.get(report_id, []),
            cited_report_id_to_correction_links,
            report_id_to_report,
        )
        for report_id in report_ids
    }


def _is_line_shown(linked_report: LinkedReport, viewed_report: Report) -> bool:
    if linked_report.relation == ReportLinkRelation.CONTINUES:
        return False
    if linked_report.relation == ReportLinkRelation.REFERS_TO:
        return is_parliamentary_question(viewed_report.report_type)
    return True


def _get_ordering_relation(linked_report: LinkedReport) -> ReportLinkRelation:
    if linked_report.cited_report is None:
        return linked_report.relation
    return ReportLinkRelation.REFERS_TO


def get_report_id_to_link_lines(
    reports: list[Report], session: Session
) -> dict[str, list[ReportLinkLineData]]:
    if not settings.is_report_link_endpoints_enabled:
        return {report.report_id: [] for report in reports}
    report_id_to_linked_reports = get_report_id_to_linked_reports(reports, session)
    return {
        report.report_id: [
            ReportLinkLineData(
                relation=linked_report.relation,
                report_slug=get_report_slug(linked_report.report.report_id),
                title=linked_report.report.title,
            )
            for linked_report in sorted(
                (
                    linked_report
                    for linked_report in report_id_to_linked_reports[report.report_id]
                    if _is_line_shown(linked_report, report)
                ),
                key=lambda linked_report: (
                    _LINE_RELATION_ORDER.index(_get_ordering_relation(linked_report)),
                    get_ordering_report(linked_report).sitting_date,
                    get_ordering_report(linked_report).report_id,
                    linked_report.cited_report is not None,
                    linked_report.report.sitting_date,
                    linked_report.report.report_id,
                ),
            )
        ]
        for report in reports
    }
