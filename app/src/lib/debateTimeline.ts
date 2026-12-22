import type { ReportDebateReportData } from '@/api/reports/getReport'
import {
  APPENDIX_LABEL,
  DEBATE_CONTINUED_LABEL,
  DEBATE_LABEL,
} from '@/constants/bills/constants'
import { REPORT_TYPE_LABELS } from '@/constants/reports/constants'
import { ReportType } from '@/constants/reports/enums'
import { APPENDIX_TITLE_PATTERN } from '@/lib/actTimeline'
import type { TimelineReading } from '@/lib/billTimeline'

// NOTE: the first row takes the site's name for its report type. A debate that opens on a ministerial statement or the Budget statement has no debate in that row, so the next report that is no appendix is the Debate and every report after it is Debate continued. Any other debate opens on its debate, so every later report is Debate continued.
export function getDebateReportLabels(
  reports: Pick<ReportDebateReportData, 'report_type' | 'title'>[]
): string[] {
  let isDebateOpen =
    reports[0]?.report_type !== ReportType.MINISTERIAL_STATEMENT &&
    reports[0]?.report_type !== ReportType.BUDGET
  return reports.map((report, index) => {
    if (index === 0) return REPORT_TYPE_LABELS[report.report_type]
    if (APPENDIX_TITLE_PATTERN.test(report.title)) return APPENDIX_LABEL
    if (isDebateOpen) return DEBATE_CONTINUED_LABEL
    isDebateOpen = true
    return DEBATE_LABEL
  })
}

// NOTE: the API sends a debate's reports in the order the record prints them, so the rows are not sorted again: a sitting's reports share one date.
export function getDebateTimelineRows(
  reports: ReportDebateReportData[]
): TimelineReading[] {
  const labels = getDebateReportLabels(reports)
  return reports.map((report, index) => ({
    reportSlug: report.report_slug,
    sittingDate: report.sitting_date,
    label: labels[index],
    billTextUrl: null,
  }))
}
