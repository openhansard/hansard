import type { SittingReportData } from '@/api/sittings/getSitting'
import { TextAttachedFileNoteMarker } from '@/components/layout/TextAttachedFileNoteMarker'
import { PopoverDivision } from '@/components/reports/PopoverDivision'
import { Badge } from '@/components/ui/badge'
import {
  NUMBER_LOCALE,
  TEXT_NOT_IN_ARCHIVE_LABEL,
  VISITED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { REPORT_TYPE_LABELS } from '@/constants/reports/constants'
import type { ReportType } from '@/constants/reports/enums'
import type { AttachedFileNoteMarker } from '@/lib/attachedFiles'
import { isTextPublished } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface ReportTypeRun {
  reportType: ReportType
  reports: SittingReportData[]
}

interface ListSittingReportsProps {
  reports: SittingReportData[]
  sittingDate: string
  noteMarkersByReportSlug: Map<string, AttachedFileNoteMarker[]>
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

function renderReportLines(
  reports: SittingReportData[],
  sittingDate: string,
  noteMarkersByReportSlug: Map<string, AttachedFileNoteMarker[]>
) {
  return (
    <ol className="list-disc space-y-2 pl-5 text-sm">
      {reports.map((report) => (
        <li key={report.report_slug}>
          <Link
            to="/reports/$reportSlug"
            params={{ reportSlug: report.report_slug }}
            className={VISITED_LINK_CLASS_NAME}
          >
            {report.title}
          </Link>
          {noteMarkersByReportSlug
            .get(report.report_slug)
            ?.map((noteMarker) => (
              <TextAttachedFileNoteMarker
                key={noteMarker.number}
                marker={noteMarker}
              />
            ))}
          {report.subtitle !== '' && (
            <span className="text-muted-foreground ml-3">
              {report.subtitle}
            </span>
          )}
          {!report.is_text_available &&
            isTextPublished(report.report_type, sittingDate) && (
              <span className="ml-3 inline-block align-middle">
                <Badge variant="outline">{TEXT_NOT_IN_ARCHIVE_LABEL}</Badge>
              </span>
            )}
          {report.division_count > 0 && (
            <span className="ml-3 inline-block align-middle">
              <PopoverDivision divisionCount={report.division_count} />
            </span>
          )}
        </li>
      ))}
    </ol>
  )
}

export function ListSittingReports({
  reports,
  sittingDate,
  noteMarkersByReportSlug,
}: ListSittingReportsProps) {
  const runs = groupReportsIntoTypeRuns(reports)
  if (runs.length <= 1) {
    return renderReportLines(reports, sittingDate, noteMarkersByReportSlug)
  }

  return (
    <div className="space-y-4">
      {runs.map((run) => (
        <div key={run.reports[0].report_slug}>
          <h3 className="text-muted-foreground pb-1 text-sm font-medium">
            {REPORT_TYPE_LABELS[run.reportType]} (
            {run.reports.length.toLocaleString(NUMBER_LOCALE)})
          </h3>
          {renderReportLines(run.reports, sittingDate, noteMarkersByReportSlug)}
        </div>
      ))}
    </div>
  )
}
