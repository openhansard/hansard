from typing import Optional

from database.report import Report
from enums import ReportLinkRelation, ReportLinkType, ReportType


def is_parliamentary_question(report_type: str) -> bool:
    return (
        report_type == ReportType.ORAL_ANSWER
        or report_type == ReportType.WRITTEN_ANSWER
        or report_type == ReportType.WRITTEN_ANSWER_TO_ORAL_QUESTION
    )


def is_correction_report(report_type: str) -> bool:
    return (
        report_type == ReportType.CLARIFICATION
        or report_type == ReportType.WRITTEN_STATEMENT
        or report_type == ReportType.PERSONAL_EXPLANATION
    )


# NOTE: two correction reports can cite each other, so their types alone do not say which one corrects. The later sitting does, and on one sitting the written statement does. Two of one kind on one sitting leave it unsaid
def _get_correcting_report(
    source_report: Report, target_report: Report
) -> Optional[Report]:
    if not is_correction_report(source_report.report_type):
        return target_report
    if not is_correction_report(target_report.report_type):
        return source_report
    if source_report.sitting_date > target_report.sitting_date:
        return source_report
    if source_report.sitting_date < target_report.sitting_date:
        return target_report
    is_source_written_statement = (
        source_report.report_type == ReportType.WRITTEN_STATEMENT
    )
    is_target_written_statement = (
        target_report.report_type == ReportType.WRITTEN_STATEMENT
    )
    if is_source_written_statement == is_target_written_statement:
        return None
    if is_source_written_statement:
        return source_report
    return target_report


def get_report_link_relation(
    link_type: ReportLinkType,
    viewed_report_id: str,
    source_report: Report,
    target_report: Report,
) -> Optional[ReportLinkRelation]:
    if link_type == ReportLinkType.REPLY:
        return ReportLinkRelation.REFERS_TO
    if link_type == ReportLinkType.CONTINUATION:
        return ReportLinkRelation.CONTINUES
    correcting_report = _get_correcting_report(source_report, target_report)
    if correcting_report is None:
        if source_report.report_id == viewed_report_id:
            return ReportLinkRelation.REFERS_TO
        return None
    if correcting_report.report_id == viewed_report_id:
        return ReportLinkRelation.CORRECTS
    return ReportLinkRelation.CORRECTED_BY
