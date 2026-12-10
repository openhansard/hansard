import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { Button } from '@/components/ui/button'
import { formatSittingDate, getToday } from '@/lib/format'
import { isIsoDate } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import { ChevronLeft, SearchX } from 'lucide-react'

interface NoticeNotFoundSittingProps {
  sittingDate: string
  latestSittingDate: string | null
  isLatestSittingDateLoading: boolean
}

function getSittingNotFoundDescription(
  sittingDate: string,
  latestSittingDate: string | null
): string {
  if (!isIsoDate(sittingDate)) {
    return 'No sitting has this address.'
  }
  return latestSittingDate !== null && sittingDate > latestSittingDate
    ? `The archive holds sittings up to ${formatSittingDate(latestSittingDate)}.`
    : 'No sitting on this date is in the archive.'
}

export function NoticeNotFoundSitting({
  sittingDate,
  latestSittingDate,
  isLatestSittingDateLoading,
}: NoticeNotFoundSittingProps) {
  return (
    <NoticeEmpty
      icon={SearchX}
      title="Sitting not found"
      description={
        isLatestSittingDateLoading && isIsoDate(sittingDate) ? (
          <span className="invisible" aria-hidden="true">
            The archive holds sittings up to {formatSittingDate(getToday())}.
          </span>
        ) : (
          getSittingNotFoundDescription(sittingDate, latestSittingDate)
        )
      }
      level="h1"
      action={
        <Button variant="outline" asChild>
          <Link to="/">
            <ChevronLeft />
            Back to home
          </Link>
        </Button>
      }
    />
  )
}
