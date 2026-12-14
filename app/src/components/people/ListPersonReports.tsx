import type { PersonReportData } from '@/api/people/getPersonReports'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { ListReportsBySitting } from '@/components/reports/ListReportsBySitting'
import { RowReportTitle } from '@/components/reports/RowReportTitle'
import { PersonReportFilter } from '@/constants/people/enums'
import { REPORT_TYPE_LABELS } from '@/constants/reports/constants'
import type { ReportType } from '@/constants/reports/enums'
import { buildSpeechAnchorId } from '@/lib/utils'
import { FileText } from 'lucide-react'

interface ListPersonReportsProps {
  reports: PersonReportData[]
  filter?: PersonReportFilter
  reportType?: ReportType
  personName: string
  hasNextPage: boolean
  isFetchingNextPage: boolean
  isFetchNextPageError: boolean
  onLoadMore: () => void
}

export function ListPersonReports({
  reports,
  filter,
  reportType,
  personName,
  hasNextPage,
  isFetchingNextPage,
  isFetchNextPageError,
  onLoadMore,
}: ListPersonReportsProps) {
  if (reports.length === 0) {
    if (reportType !== undefined) {
      return (
        <NoticeEmpty
          icon={FileText}
          title="No reports match this type"
          description={`The archive has no reports of type "${REPORT_TYPE_LABELS[reportType]}" where ${personName} spoke.`}
          level="h3"
        />
      )
    }
    if (filter === PersonReportFilter.ASKED) {
      return (
        <NoticeEmpty
          icon={FileText}
          title="No questions found"
          description={`The archive has no parliamentary questions asked by ${personName}.`}
          level="h3"
        />
      )
    }
    return (
      <NoticeEmpty
        icon={FileText}
        title="No paragraphs found"
        description={`The archive has no paragraphs credited to ${personName}.`}
        level="h3"
      />
    )
  }

  return (
    <ListReportsBySitting
      reports={reports}
      hasNextPage={hasNextPage}
      isFetchingNextPage={isFetchingNextPage}
      isFetchNextPageError={isFetchNextPageError}
      onLoadMore={onLoadMore}
      renderLine={(report) => (
        <RowReportTitle
          reportSlug={report.report_slug}
          title={report.title}
          subtitle={report.subtitle}
          reportType={report.report_type}
          sittingDate={report.sitting_date}
          divisionCount={report.division_count}
          hash={
            report.first_speech_ordinal === null
              ? undefined
              : buildSpeechAnchorId(report.first_speech_ordinal)
          }
        />
      )}
    />
  )
}
