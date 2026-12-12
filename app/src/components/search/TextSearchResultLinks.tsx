import type { ReportLinkLineData } from '@/api/reports/getReportLinks'
import { NoticeReferencedReport } from '@/components/reports/NoticeReferencedReport'
import { formatQuestionLinkLabel } from '@/lib/reportLinks'

interface TextSearchResultLinksProps {
  links: ReportLinkLineData[]
}

export function TextSearchResultLinks({ links }: TextSearchResultLinksProps) {
  return links.map((link) => (
    <NoticeReferencedReport
      key={`${link.relation}-${link.report_slug}`}
      label={formatQuestionLinkLabel(link.relation)}
      report={link}
    />
  ))
}
