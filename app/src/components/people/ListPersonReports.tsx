import type { PersonReportData } from '@/api/people/getPersonReports'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { PopoverDivision } from '@/components/reports/PopoverDivision'
import { PopoverReportType } from '@/components/reports/PopoverReportType'
import { VISITED_EMPHASISED_LINK_CLASS_NAME } from '@/constants/constants'
import { PersonReportFilter } from '@/constants/people/enums'
import { REPORT_TYPE_LABELS } from '@/constants/reports/constants'
import type { ReportType } from '@/constants/reports/enums'
import { formatParliament, formatSittingDate } from '@/lib/format'
import { buildSpeechAnchorId, formatCount } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import { FileText } from 'lucide-react'

interface ListPersonReportsProps {
  reports: PersonReportData[]
  filter?: PersonReportFilter
  reportType?: ReportType
  personName: string
}

export function ListPersonReports({
  reports,
  filter,
  reportType,
  personName,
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
    <ol>
      {reports.map((report) => (
        <li
          key={report.report_slug}
          className="border-separator flex flex-col gap-1 border-b py-3 last:border-b-0"
        >
          <Link
            to="/reports/$reportSlug"
            params={{ reportSlug: report.report_slug }}
            hash={
              report.first_speech_ordinal === null
                ? undefined
                : buildSpeechAnchorId(report.first_speech_ordinal)
            }
            hashScrollIntoView={false}
            className={VISITED_EMPHASISED_LINK_CLASS_NAME}
          >
            {report.title}
          </Link>
          <span className="text-muted-foreground flex flex-wrap items-center gap-x-3 gap-y-1 text-sm">
            <span>{formatSittingDate(report.sitting_date)}</span>
            <span>{formatParliament(report.parliament_number)}</span>
            <PopoverReportType
              reportType={report.report_type}
              variant="tag-quiet"
            />
            {report.speech_count > 0 && (
              <span>
                {formatCount(report.speech_count, 'paragraph', 'paragraphs')}
              </span>
            )}
            {report.division_count > 0 && (
              <PopoverDivision divisionCount={report.division_count} />
            )}
          </span>
        </li>
      ))}
    </ol>
  )
}
