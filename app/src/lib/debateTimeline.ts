import type { ReportDebateReportData } from '@/api/reports/getReport'
import {
  APPENDIX_LABEL,
  DEBATE_CONTINUED_LABEL,
  DEBATE_LABEL,
  FIRST_SPEAKER_LABEL_PREFIX,
} from '@/constants/bills/constants'
import { REPORT_TYPE_LABELS } from '@/constants/reports/constants'
import { ReportType } from '@/constants/reports/enums'
import { APPENDIX_TITLE_PATTERN } from '@/lib/actTimeline'
import type { TimelineReading } from '@/lib/billTimeline'

// NOTE: a debate on the speech that opened a session is about a speech given on an earlier day, so its first row is the Debate. The record types the ones before 1968 three ways.
const OPENING_SPEECH_REPORT_TYPES: ReportType[] = [
  ReportType.PRESIDENT_ADDRESS,
  ReportType.YANG_DI_MESSAGE,
  ReportType.MISC,
]

// NOTE: a row names the first person to speak in its report, since a long debate read Debate continued on nearly every row. Royce's ruling of 31 Dec 2026. A debate that opens on a ministerial statement or the Budget statement names that statement on its first row, and an appendix stays Appendix.
// NOTE: a report with no such name takes the older label. The first row takes the site's name for its report type, or Debate for the types above. After a statement the next report that is no appendix is the Debate and every report after it is Debate continued. Any other debate opens on its debate, so every later report is Debate continued.
export function getDebateReportLabels(
  reports: Pick<
    ReportDebateReportData,
    'report_type' | 'title' | 'first_speaker_name'
  >[]
): string[] {
  const isOpenedByStatement =
    reports[0]?.report_type === ReportType.MINISTERIAL_STATEMENT ||
    reports[0]?.report_type === ReportType.BUDGET
  let isDebateOpen = !isOpenedByStatement
  return reports.map((report, index) => {
    const firstSpeakerLabel = report.first_speaker_name
      ? `${FIRST_SPEAKER_LABEL_PREFIX}${report.first_speaker_name}`
      : null
    if (index === 0) {
      if (firstSpeakerLabel !== null && !isOpenedByStatement) {
        return firstSpeakerLabel
      }
      return OPENING_SPEECH_REPORT_TYPES.includes(report.report_type)
        ? DEBATE_LABEL
        : REPORT_TYPE_LABELS[report.report_type]
    }
    if (APPENDIX_TITLE_PATTERN.test(report.title)) return APPENDIX_LABEL
    const debateLabel = isDebateOpen ? DEBATE_CONTINUED_LABEL : DEBATE_LABEL
    isDebateOpen = true
    return firstSpeakerLabel ?? debateLabel
  })
}

// NOTE: the API sends a debate's reports in the order the record prints them, except that the part that opens a one-day debate comes first, so the rows are not sorted again: a sitting's reports share one date.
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
