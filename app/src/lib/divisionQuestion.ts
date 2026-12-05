import { ReportType } from '@/constants/reports/enums'

// NOTE: a Bill's question names only the reading, which the report title
// already tells the reader, so it is not shown (Royce's ruling of 6 Dec 2026).
// The reading pattern catches the two 2004 readings filed under a motion.
const BILL_READING_PATTERN = /Bill be now read/

export function isDivisionOnBill(
  reportType: ReportType | null,
  questionText: string
): boolean {
  return (
    reportType === ReportType.BILL || BILL_READING_PATTERN.test(questionText)
  )
}
