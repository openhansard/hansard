import type { SittingReportData } from '@/api/sittings/getSitting'
import { PopoverDivision } from '@/components/reports/PopoverDivision'
import { Badge } from '@/components/ui/badge'
import {
  NUMBER_LOCALE,
  TEXT_NOT_IN_ARCHIVE_LABEL,
  VISITED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { REPORT_TYPE_LABELS } from '@/constants/reports/constants'
import type { ReportType } from '@/constants/reports/enums'
import { isTextPublished } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface ReportTypeRun {
  reportType: ReportType
  reports: SittingReportData[]
}

interface ListSittingReportsProps {
  reports: SittingReportData[]
  sittingDate: string
}

// Runs follow the order the record prints, so no report moves. A type that
// comes back later in the sitting starts a new run.
function groupReportsIntoTypeRuns(
  reports: SittingReportData[]
): ReportTypeRun[] {
  const runs: ReportTypeRun[] = []
  let lastRun: ReportTypeRun | undefined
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

function renderReportLines(reports: SittingReportData[], sittingDate: string) {
  return (
    <ol className="space-y-1 text-sm">
      {reports.map((report) => (
        <li
          key={report.report_slug}
          className="flex flex-wrap items-center gap-x-3 gap-y-1"
        >
          <Link
            to="/reports/$reportSlug"
            params={{ reportSlug: report.report_slug }}
            className={VISITED_LINK_CLASS_NAME}
          >
            {report.title}
          </Link>
          {report.subtitle !== '' && (
            <span className="text-muted-foreground">{report.subtitle}</span>
          )}
          {!report.is_text_available &&
            isTextPublished(report.report_type, sittingDate) && (
              <Badge variant="outline">{TEXT_NOT_IN_ARCHIVE_LABEL}</Badge>
            )}
          {report.division_count > 0 && (
            <PopoverDivision divisionCount={report.division_count} />
          )}
        </li>
      ))}
    </ol>
  )
}

export function ListSittingReports({
  reports,
  sittingDate,
}: ListSittingReportsProps) {
  const runs = groupReportsIntoTypeRuns(reports)
  if (runs.length <= 1) return renderReportLines(reports, sittingDate)

  return (
    <div className="space-y-4">
      {runs.map((run) => (
        <div key={run.reports[0].report_slug}>
          <h3 className="text-muted-foreground pb-1 text-sm font-medium">
            {REPORT_TYPE_LABELS[run.reportType]} (
            {run.reports.length.toLocaleString(NUMBER_LOCALE)})
          </h3>
          {renderReportLines(run.reports, sittingDate)}
        </div>
      ))}
    </div>
  )
}
