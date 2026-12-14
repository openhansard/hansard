import type { MinistryReportData } from '@/api/offices/getMinistryReports'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { ListReportsBySitting } from '@/components/reports/ListReportsBySitting'
import { RowReportTitle } from '@/components/reports/RowReportTitle'
import { FileText } from 'lucide-react'

interface ListMinistryReportsProps {
  reports: MinistryReportData[]
  ministryName: string
  hasNextPage: boolean
  isFetchingNextPage: boolean
  isFetchNextPageError: boolean
  onLoadMore: () => void
}

export function ListMinistryReports({
  reports,
  ministryName,
  hasNextPage,
  isFetchingNextPage,
  isFetchNextPageError,
  onLoadMore,
}: ListMinistryReportsProps) {
  if (reports.length === 0) {
    return (
      <NoticeEmpty
        icon={FileText}
        title="No questions found"
        description={`The archive has no parliamentary questions put to ${ministryName}.`}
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
          isTextAvailable={report.is_text_available}
        />
      )}
    />
  )
}
