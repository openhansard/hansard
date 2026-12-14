import { NUMBER_LOCALE } from '@/constants/constants'
import { REPORT_TYPE_LABELS } from '@/constants/reports/constants'
import type { ReportType } from '@/constants/reports/enums'
import { groupReportsIntoTypeRuns } from '@/lib/reportRuns'
import type { ReactNode } from 'react'

interface ListReportRunsProps<
  T extends { report_slug: string; report_type: ReportType },
> {
  reports: T[]
  headingLevel: 'h3' | 'h4'
  renderLine: (report: T) => ReactNode
}

function renderReportLines<T extends { report_slug: string }>(
  reports: T[],
  renderLine: (report: T) => ReactNode
) {
  return (
    <ol className="list-disc space-y-2 pl-5 text-sm">
      {reports.map((report) => (
        <li key={report.report_slug}>{renderLine(report)}</li>
      ))}
    </ol>
  )
}

export function ListReportRuns<
  T extends { report_slug: string; report_type: ReportType },
>({ reports, headingLevel, renderLine }: ListReportRunsProps<T>) {
  const Heading = headingLevel
  const runs = groupReportsIntoTypeRuns(reports)
  if (runs.length <= 1) return renderReportLines(reports, renderLine)

  return (
    <div className="space-y-4">
      {runs.map((run) => (
        <div key={run.reports[0].report_slug}>
          <Heading className="text-muted-foreground pb-1 text-sm font-medium">
            {REPORT_TYPE_LABELS[run.reportType]} (
            {run.reports.length.toLocaleString(NUMBER_LOCALE)})
          </Heading>
          {renderReportLines(run.reports, renderLine)}
        </div>
      ))}
    </div>
  )
}
