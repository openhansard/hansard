export interface ReportSitting<T extends { sitting_date: string }> {
  sittingDate: string
  reports: T[]
}

export function getSittingHeadingId(sittingDate: string): string {
  return `sitting-${sittingDate}`
}

// Both lists arrive newest sitting first, so the reports of one sitting are
// side by side and a sitting never comes back later.
export function groupReportsBySitting<T extends { sitting_date: string }>(
  reports: T[]
): ReportSitting<T>[] {
  const sittings: ReportSitting<T>[] = []
  let lastSitting: ReportSitting<T> | undefined
  for (const report of reports) {
    if (lastSitting?.sittingDate === report.sitting_date) {
      lastSitting.reports.push(report)
    } else {
      lastSitting = { sittingDate: report.sitting_date, reports: [report] }
      sittings.push(lastSitting)
    }
  }
  return sittings
}

// While another page is coming, the next page may continue the last sitting,
// so it waits until the page lands and its report counts are whole.
export function getSittingsToShow<T extends { sitting_date: string }>(
  sittings: ReportSitting<T>[],
  isLastSittingHeldBack: boolean
): ReportSitting<T>[] {
  return isLastSittingHeldBack ? sittings.slice(0, -1) : sittings
}
