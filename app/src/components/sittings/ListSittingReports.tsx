import type { SittingReportData } from '@/api/sittings/getSitting'
import { TextAttachedFileNoteMarkers } from '@/components/layout/TextAttachedFileNoteMarkers'
import { ListReportRuns } from '@/components/reports/ListReportRuns'
import { RowReportTitle } from '@/components/reports/RowReportTitle'
import type { AttachedFileNoteMarker } from '@/lib/attachedFiles'

interface ListSittingReportsProps {
  reports: SittingReportData[]
  sittingDate: string
  noteMarkersByReportSlug: Map<string, AttachedFileNoteMarker[]>
}

export function ListSittingReports({
  reports,
  sittingDate,
  noteMarkersByReportSlug,
}: ListSittingReportsProps) {
  return (
    <ListReportRuns
      reports={reports}
      headingLevel="h3"
      renderLine={(report) => (
        <RowReportTitle
          reportSlug={report.report_slug}
          title={report.title}
          subtitle={report.subtitle}
          reportType={report.report_type}
          sittingDate={sittingDate}
          divisionCount={report.division_count}
          isTextAvailable={report.is_text_available}
          markers={
            <TextAttachedFileNoteMarkers
              markers={noteMarkersByReportSlug.get(report.report_slug) ?? []}
            />
          }
        />
      )}
    />
  )
}
