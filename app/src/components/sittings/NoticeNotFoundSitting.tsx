import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { Button } from '@/components/ui/button'
import { formatSittingDate } from '@/lib/format'
import { Link } from '@tanstack/react-router'
import { ChevronLeft, SearchX } from 'lucide-react'

interface NoticeNotFoundSittingProps {
  sittingDate: string
  latestSittingDate: string | null
}

function getSittingNotFoundDescription(
  sittingDate: string,
  latestSittingDate: string | null
): string {
  return latestSittingDate !== null && sittingDate > latestSittingDate
    ? `The archive holds sittings up to ${formatSittingDate(latestSittingDate)}.`
    : 'No sitting on this date is in the archive.'
}

export function NoticeNotFoundSitting({
  sittingDate,
  latestSittingDate,
}: NoticeNotFoundSittingProps) {
  return (
    <NoticeEmpty
      icon={SearchX}
      title="Sitting not found"
      description={getSittingNotFoundDescription(
        sittingDate,
        latestSittingDate
      )}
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
