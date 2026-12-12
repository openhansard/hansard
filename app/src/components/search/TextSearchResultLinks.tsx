import type { ReportLinkLineData } from '@/api/reports/getReportLinks'
import { NoticeReferencedReport } from '@/components/reports/NoticeReferencedReport'
import { REPORT_LINK_RELATION_LABELS } from '@/constants/reports/constants'

interface TextSearchResultLinksProps {
  links: ReportLinkLineData[]
}

export function TextSearchResultLinks({ links }: TextSearchResultLinksProps) {
  return links.map((link) => (
    <NoticeReferencedReport
      key={`${link.relation}-${link.report_slug}`}
      label={REPORT_LINK_RELATION_LABELS[link.relation]}
      report={link}
    />
  ))
}
