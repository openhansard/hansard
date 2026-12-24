from enums import ReportType, ReportTypeGroup


# NOTE: the same as REPORT_TYPE_GROUPS in app/src/constants/reports/constants.ts
def get_report_types_in_group(
    report_type_group: ReportTypeGroup,
) -> tuple[ReportType, ...]:
    if report_type_group == ReportTypeGroup.QUESTION:
        return (
            ReportType.ORAL_ANSWER,
            ReportType.WRITTEN_ANSWER,
            ReportType.WRITTEN_ANSWER_TO_ORAL_QUESTION,
        )
    if report_type_group == ReportTypeGroup.BILLS_AND_BUDGET:
        return (
            ReportType.BILL,
            ReportType.BILL_INTRODUCTION,
            ReportType.ASSENT_TO_BILLS_PASSED,
            ReportType.BUDGET,
        )
    if report_type_group == ReportTypeGroup.STATEMENT:
        return (
            ReportType.MINISTERIAL_STATEMENT,
            ReportType.CLARIFICATION,
            ReportType.WRITTEN_STATEMENT,
            ReportType.PERSONAL_EXPLANATION,
            ReportType.SPEAKER,
            ReportType.DEPUTY_SPEAKER,
        )
    return (
        ReportType.MOTION,
        ReportType.ADJOURNMENT_MATTER,
        ReportType.POINT_OF_ORDER,
        ReportType.PETITION,
        ReportType.PRESIDENT_ADDRESS,
        ReportType.YANG_DI_MESSAGE,
        ReportType.ADMIN_OATHS,
        ReportType.TRIBUTE,
        ReportType.OBITUARY_SPEECH,
        ReportType.MISCELLANEOUS,
    )
