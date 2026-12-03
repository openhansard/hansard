import type { SittingReportData } from '@/api/sittings/getSitting'
import { BadgeReportType } from '@/components/reports/BadgeReportType'
import { PopoverDivision } from '@/components/reports/PopoverDivision'
import { Badge } from '@/components/ui/badge'
import {
  TEXT_NOT_IN_ARCHIVE_LABEL,
  VISITED_EMPHASISED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { isTextPublished } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface ListSittingReportsProps {
  reports: SittingReportData[]
  sittingDate: string
}

export function ListSittingReports({
  reports,
  sittingDate,
}: ListSittingReportsProps) {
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
            className={VISITED_EMPHASISED_LINK_CLASS_NAME}
          >
            {report.title}
          </Link>
          <span className="text-muted-foreground flex flex-wrap items-center gap-x-3 gap-y-1 text-sm">
            {report.subtitle !== '' && <span>{report.subtitle}</span>}
            <BadgeReportType
              reportType={report.report_type}
              variant="tag-quiet"
            />
            {!report.is_text_available &&
              isTextPublished(report.report_type, sittingDate) && (
                <Badge variant="outline">{TEXT_NOT_IN_ARCHIVE_LABEL}</Badge>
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
