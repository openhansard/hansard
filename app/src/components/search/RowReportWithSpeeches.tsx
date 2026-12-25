import type { ReportLinkLineData } from '@/api/reports/getReportLinks'
import { PopoverDivision } from '@/components/reports/PopoverDivision'
import { PopoverReportType } from '@/components/reports/PopoverReportType'
import { TextReportSubtitle } from '@/components/reports/TextReportSubtitle'
import { TextSearchResultLinks } from '@/components/search/TextSearchResultLinks'
import { Badge } from '@/components/ui/badge'
import {
  TEXT_NOT_IN_ARCHIVE_LABEL,
  VISITED_LINK_CLASS_NAME,
} from '@/constants/constants'
import type { ReportType } from '@/constants/reports/enums'
import { formatParliament, formatSittingDate } from '@/lib/format'
import { buildSpeechAnchorId, isTextPublished } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { ReactNode } from 'react'

interface RowReportWithSpeechesProps {
  report: {
    report_slug: string
    title: string
    subtitle: string
    report_type: ReportType
    sitting_date: string
    parliament_number: number
    reading_label: string
    division_count: number
    report_links: ReportLinkLineData[]
  }
  isTextAvailable?: boolean
  speechOrdinal: number | null
  highlightWords: string | undefined
  children: ReactNode
}

export function RowReportWithSpeeches({
  report,
  isTextAvailable,
  speechOrdinal,
  highlightWords,
  children,
}: RowReportWithSpeechesProps) {
  return (
    <li className="border-separator space-y-2 border-b py-4 last:border-b-0">
      <div className="flex flex-wrap items-baseline gap-x-3">
        <h3 className="min-w-0 font-serif text-base font-semibold break-words lg:text-lg">
          <Link
            to="/reports/$reportSlug"
            params={{ reportSlug: report.report_slug }}
            search={{ hl: highlightWords }}
            hash={
              speechOrdinal === null
                ? undefined
                : buildSpeechAnchorId(speechOrdinal)
            }
            hashScrollIntoView={false}
            className={VISITED_LINK_CLASS_NAME}
          >
            {report.title}
          </Link>
        </h3>
        <TextReportSubtitle subtitle={report.subtitle} />
      </div>
      <div className="text-muted-foreground flex flex-wrap items-center gap-x-3 gap-y-1 text-sm">
        <span>{formatSittingDate(report.sitting_date)}</span>
        <span>{formatParliament(report.parliament_number)}</span>
        <PopoverReportType
          reportType={report.report_type}
          variant="tag-quiet"
        />
        {report.reading_label !== '' && <span>{report.reading_label}</span>}
        {isTextAvailable === false &&
          isTextPublished(report.report_type, report.sitting_date) && (
            <Badge variant="outline">{TEXT_NOT_IN_ARCHIVE_LABEL}</Badge>
          )}
        {report.division_count > 0 && (
          <PopoverDivision divisionCount={report.division_count} />
        )}
      </div>
      <TextSearchResultLinks links={report.report_links} />
      {children}
    </li>
  )
}
