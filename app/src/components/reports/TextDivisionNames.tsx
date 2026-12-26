import { LinkExternal } from '@/components/layout/LinkExternal'
import { formatSittingDate } from '@/lib/format'

interface TextDivisionNamesProps {
  minutesSittingDate: string | null
  minutesFileUrl: string | null
}

function buildMinutesLabel(minutesSittingDate: string | null): string {
  return minutesSittingDate === null
    ? 'Minutes'
    : `Minutes, ${formatSittingDate(minutesSittingDate)}`
}

export function TextDivisionNames({
  minutesSittingDate,
  minutesFileUrl,
}: TextDivisionNamesProps) {
  const label = buildMinutesLabel(minutesSittingDate)

  return (
    <p className="text-muted-foreground mt-3 text-sm leading-5">
      Names:{' '}
      {minutesFileUrl === null ? (
        label
      ) : (
        <LinkExternal href={minutesFileUrl}>{label}</LinkExternal>
      )}
    </p>
  )
}
