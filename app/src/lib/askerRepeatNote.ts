import type { AskerData, ContinuedReportData } from '@/api/reports/getReport'
import {
  REPEAT_CONTINUED_NOTE,
  REPEAT_CONTINUED_REPORT_NOTE,
  REPEAT_DEFERRED_NOTE,
  REPEAT_FURTHER_INFORMATION_NOTE,
  REPEAT_LABEL_CONTINUED,
  REPEAT_LABEL_ONE_REPORT,
  REPEAT_LABEL_SEVERAL_REPORTS,
  REPEAT_REST_OF_EXCHANGE_LINK_LABEL,
  REPEAT_SEVERAL_DEFERRED_NOTE,
  REPEAT_SEVERAL_REPORTS_NOTE,
  REPEAT_START_OF_EXCHANGE_LINK_LABEL,
  REPEAT_TAKEN_IN_STATEMENT_NOTE,
  REPEAT_WRITTEN_COPY_NOTE,
} from '@/constants/reports/constants'
import { RepeatKind } from '@/constants/reports/enums'
import { formatSittingDate } from '@/lib/format'

export interface AskerNoteLink {
  reportSlug: string
  label: string
}

export interface AskerNote {
  label: string
  text: string
  links: AskerNoteLink[]
}

function getRepeatKindNote(kind: RepeatKind): string {
  switch (kind) {
    case RepeatKind.DEFERRED:
      return REPEAT_DEFERRED_NOTE
    case RepeatKind.WRITTEN_COPY:
      return REPEAT_WRITTEN_COPY_NOTE
    case RepeatKind.CONTINUED:
      return REPEAT_CONTINUED_NOTE
    case RepeatKind.FURTHER_INFORMATION:
      return REPEAT_FURTHER_INFORMATION_NOTE
    case RepeatKind.TAKEN_IN_STATEMENT:
      return REPEAT_TAKEN_IN_STATEMENT_NOTE
  }
}

function buildReportLinkLabel(title: string, sittingDate: string): string {
  return `${title}, ${formatSittingDate(sittingDate)}`
}

export function getAskerNote(
  asker: AskerData,
  continuedReports: ContinuedReportData[]
): AskerNote | null {
  if (asker.repeat_of.length > 1) {
    const isAllDeferred = asker.repeat_of.every(
      (repeat) => repeat.kind === RepeatKind.DEFERRED
    )
    return {
      label: REPEAT_LABEL_SEVERAL_REPORTS,
      text: isAllDeferred
        ? REPEAT_SEVERAL_DEFERRED_NOTE
        : REPEAT_SEVERAL_REPORTS_NOTE,
      links: asker.repeat_of.map((repeat) => ({
        reportSlug: repeat.report_slug,
        label: buildReportLinkLabel(repeat.title, repeat.sitting_date),
      })),
    }
  }
  if (asker.repeat_of.length === 1) {
    const [repeat] = asker.repeat_of
    const linkLabel =
      repeat.kind === RepeatKind.CONTINUED
        ? `${REPEAT_START_OF_EXCHANGE_LINK_LABEL}, ${formatSittingDate(repeat.sitting_date)}`
        : buildReportLinkLabel(repeat.title, repeat.sitting_date)
    return {
      label: REPEAT_LABEL_ONE_REPORT,
      text: getRepeatKindNote(repeat.kind),
      links: [{ reportSlug: repeat.report_slug, label: linkLabel }],
    }
  }
  if (continuedReports.length > 0) {
    return {
      label: REPEAT_LABEL_CONTINUED,
      text: REPEAT_CONTINUED_REPORT_NOTE,
      links: continuedReports.map((continuedReport) => ({
        reportSlug: continuedReport.report_slug,
        label: `${REPEAT_REST_OF_EXCHANGE_LINK_LABEL}, ${formatSittingDate(continuedReport.sitting_date)}`,
      })),
    }
  }
  return null
}
