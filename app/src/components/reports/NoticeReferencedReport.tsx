import type { ReferencedReportData } from '@/api/reports/getReport'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface NoticeReferencedReportProps {
  label: string
  report: ReferencedReportData
}

export function NoticeReferencedReport({
  label,
  report,
}: NoticeReferencedReportProps) {
  return (
    <p className="text-muted-foreground text-sm">
      {label}:{' '}
      <Link
        to="/reports/$reportSlug"
        params={{ reportSlug: report.report_slug }}
        className={cn(
          UNDERLINED_LINK_CLASS_NAME,
          'visited:text-visited font-medium'
        )}
      >
        {report.title}
      </Link>
    </p>
  )
}
