import type { ReportDebateReportData } from '@/api/reports/getReport'
import { ListTimelineReadings } from '@/components/reports/ListTimelineReadings'
import { PopoverTimelineMenu } from '@/components/reports/PopoverTimelineMenu'
import { DEBATE_TIMELINE_LABEL } from '@/constants/bills/constants'
import { getDebateTimelineRows } from '@/lib/debateTimeline'

interface PopoverTimelineDebateProps {
  debateReports: ReportDebateReportData[]
  reportSlug: string
  align: 'start' | 'end'
}

export function PopoverTimelineDebate({
  debateReports,
  reportSlug,
  align,
}: PopoverTimelineDebateProps) {
  return (
    <PopoverTimelineMenu label={DEBATE_TIMELINE_LABEL} align={align}>
      <ListTimelineReadings
        rows={getDebateTimelineRows(debateReports)}
        reportSlug={reportSlug}
      />
    </PopoverTimelineMenu>
  )
}
