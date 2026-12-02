import type { ReportDivisionData } from '@/api/reports/getReport'
import { LinkExternal } from '@/components/layout/LinkExternal'
import { DivisionVoteListSource } from '@/constants/divisions/enums'
import { formatSittingDate } from '@/lib/format'

interface TextDivisionNamesProps {
  division: ReportDivisionData
}

function buildMinutesLabel(minutesSittingDate: string | null): string {
  return minutesSittingDate === null
    ? 'Votes and Proceedings'
    : `Votes and Proceedings, ${formatSittingDate(minutesSittingDate)}`
}

function renderSource(division: ReportDivisionData) {
  if (division.list_source === DivisionVoteListSource.HANSARD) return 'Hansard'
  const label = buildMinutesLabel(division.minutes_sitting_date)
  return division.minutes_file_url === null ? (
    label
  ) : (
    <LinkExternal href={division.minutes_file_url}>{label}</LinkExternal>
  )
}

export function TextDivisionNames({ division }: TextDivisionNamesProps) {
  return (
    <p className="text-muted-foreground mt-3 text-sm leading-5">
      Names: {renderSource(division)}
    </p>
  )
}
