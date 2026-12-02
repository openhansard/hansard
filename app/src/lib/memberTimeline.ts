import type { PrintedRangeData } from '@/api/offices/getOffices'
import type {
  PersonBillData,
  PersonBillReportData,
} from '@/api/people/getPersonBills'
import { BillReportRole } from '@/constants/bills/enums'
import { RANGE_SEPARATOR } from '@/constants/constants'
import { formatSittingDate } from '@/lib/format'
import { formatCount } from '@/lib/utils'

export interface MemberTimelineBill {
  bill: PersonBillData
  firstReport: PersonBillReportData
}

export function getPrintedRangeSittingDates(range: PrintedRangeData): string[] {
  const firstSittingDate = range.first_print.sitting_date
  const lastSittingDate = range.last_print.sitting_date
  return firstSittingDate === lastSittingDate
    ? [firstSittingDate]
    : [firstSittingDate, lastSittingDate]
}

export function formatPrintedRangeSittingCount(sittingCount: number): string {
  return formatCount(sittingCount, 'sitting', 'sittings')
}

export function formatPersonBillDates(reports: PersonBillReportData[]): string {
  const firstSittingDate = reports[0].sitting_date
  const lastSittingDate = reports[reports.length - 1].sitting_date
  return firstSittingDate === lastSittingDate
    ? formatSittingDate(firstSittingDate)
    : `${formatSittingDate(firstSittingDate)}${RANGE_SEPARATOR}${formatSittingDate(lastSittingDate)}`
}

export function formatPersonBillParagraphCount(bill: PersonBillData): string {
  const paragraphCount =
    bill.reading_speech_count + bill.budget_debate_speech_count
  return formatCount(paragraphCount, 'paragraph', 'paragraphs')
}

export function isEveryPersonBillReportBudgetDebate(
  bill: PersonBillData
): boolean {
  return bill.reports.every(
    (report) => report.role === BillReportRole.BUDGET_DEBATE
  )
}
