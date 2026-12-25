import { Button } from '@/components/ui/button'
import { AnalyticsEvent } from '@/constants/analytics/enums'
import { countEvent } from '@/lib/analytics'
import { Link } from '@tanstack/react-router'
import { ChevronLeft, TriangleAlert } from 'lucide-react'
import { useEffect } from 'react'

export function NoticeErrorSearchTimedOut() {
  useEffect(function countSearchTimedOut() {
    countEvent(AnalyticsEvent.SEARCH_TIMED_OUT)
  }, [])
  return (
    <div
      role="alert"
      className="flex w-full flex-col items-center justify-center gap-12 py-24"
    >
      <div className="flex flex-col items-center justify-center gap-3 text-center">
        <TriangleAlert
          size={40}
          aria-hidden="true"
          className="text-destructive"
        />
        <h2 className="text-foreground text-base font-semibold">
          The search took too long
        </h2>
        <p className="text-muted-foreground max-w-100 text-sm">
          Choose a Type, or set From and To dates to search a shorter period.
        </p>
      </div>
      <div className="flex flex-row flex-wrap items-center justify-center gap-4">
        <Button variant="outline" asChild>
          <Link to="/">
            <ChevronLeft />
            Back to home
          </Link>
        </Button>
      </div>
    </div>
  )
}
