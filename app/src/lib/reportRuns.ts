import type { ReportType } from '@/constants/reports/enums'

export interface ReportTypeRun<T extends { report_type: ReportType }> {
  reportType: ReportType
  reports: T[]
}

// Runs follow the order the record prints, so no report moves. A type that
// comes back later in the sitting starts a new run.
export function groupReportsIntoTypeRuns<T extends { report_type: ReportType }>(
  reports: T[]
): ReportTypeRun<T>[] {
  const runs: ReportTypeRun<T>[] = []
  let lastRun: ReportTypeRun<T> | undefined
  for (const report of reports) {
    if (lastRun?.reportType === report.report_type) {
      lastRun.reports.push(report)
    } else {
      lastRun = { reportType: report.report_type, reports: [report] }
      runs.push(lastRun)
    }
  }
  return runs
}
