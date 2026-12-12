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


def get_report_link_relation(
    link_type: ReportLinkType,
    is_viewed_report_the_source: bool,
    source_report_type: str,
) -> ReportLinkRelation:
    if link_type == ReportLinkType.REPLY:
        return ReportLinkRelation.REFERS_TO
    if link_type == ReportLinkType.CONTINUATION:
        return ReportLinkRelation.CONTINUES
    if is_correction_report(source_report_type) == is_viewed_report_the_source:
        return ReportLinkRelation.CORRECTS
    return ReportLinkRelation.CORRECTED_BY
