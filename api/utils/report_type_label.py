from enums import ReportType


# NOTE: the words of REPORT_TYPE_LABELS in app/src/constants/reports/constants.ts; a type missing here prints as the record stores it, as BadgeReportType.tsx does
def get_report_type_label(report_type: str) -> str:
    if report_type == ReportType.ORAL_ANSWER:
        return "Oral answer"
    if report_type == ReportType.WRITTEN_ANSWER:
        return "Written answer"
    if report_type == ReportType.WRITTEN_ANSWER_TO_ORAL_QUESTION:
        return "Written answer to oral question"
    if report_type == ReportType.CLARIFICATION:
        return "Clarification"
    if report_type == ReportType.MOTION:
        return "Motion"
    if report_type == ReportType.ADJOURNMENT_MATTER:
        return "Adjournment matter"
    if report_type == ReportType.BILL:
        return "Bill"
    if report_type == ReportType.BILL_INTRODUCTION:
        return "Bill introduction"
    if report_type == ReportType.MINISTERIAL_STATEMENT:
        return "Ministerial statement"
    if report_type == ReportType.WRITTEN_STATEMENT:
        return "Written statement"
    if report_type == ReportType.BUDGET:
        return "Budget"
    if report_type == ReportType.SPEAKER:
        return "Presiding officer's statement"
    if report_type == ReportType.DEPUTY_SPEAKER:
        return "Deputy Speaker's statement"
    if report_type == ReportType.PERSONAL_EXPLANATION:
        return "Personal explanation"
    if report_type == ReportType.POINT_OF_ORDER:
        return "Point of order"
    if report_type == ReportType.TRIBUTE:
        return "Tribute"
    if report_type == ReportType.PRESIDENT_ADDRESS:
        return "President's address"
    if report_type == ReportType.PETITION:
        return "Petition"
    if report_type == ReportType.ADMIN_OATHS:
        return "Administration of oaths"
    if report_type == ReportType.OBITUARY_SPEECH:
        return "Obituary speech"
    if report_type == ReportType.YANG_DI_MESSAGE:
        return "Message from the Yang di-Pertuan Negara"
    if report_type == ReportType.MISCELLANEOUS:
        return "Miscellaneous"
    if report_type == ReportType.ASSENT_TO_BILLS_PASSED:
        return "Assent to Bills passed"
    return report_type
