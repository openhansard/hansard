import type { ReportLinkData } from '@/api/reports/getReportLinks'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { REPORT_LINK_RELATION_LABELS } from '@/constants/reports/constants'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface TextReportLinkLinesProps {
  links: ReportLinkData[]
}

export function TextReportLinkLines({ links }: TextReportLinkLinesProps) {
  return links.map((link) => (
    <p
      key={`${link.relation}-${link.report_slug}`}
      className="text-muted-foreground text-sm"
    >
      {REPORT_LINK_RELATION_LABELS[link.relation]}{' '}
      <Link
        to="/reports/$reportSlug"
        params={{ reportSlug: link.report_slug }}
        className={cn(
          UNDERLINED_LINK_CLASS_NAME,
          'visited:text-visited font-medium'
        )}
      >
        {link.title}
      </Link>
    </p>
  ))
}
