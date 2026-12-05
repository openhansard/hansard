import { useGetRefresh } from '@/api/refresh/getRefresh'
import { ABOUT_NOT_OFFICIAL_SECTION_ID } from '@/constants/about/constants'
import { LINK_CLASS_NAME } from '@/constants/constants'
import { formatSittingDate, getToday } from '@/lib/format'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

export function SiteFooter() {
  const refresh = useGetRefresh()
  const lastCheckedDate = refresh.isLoading
    ? getToday()
    : (refresh.data?.last_checked_date ?? null)

  return (
    <footer className="bg-muted text-muted-foreground border-separator border-t">
      <div className="max-w-page-xl mx-auto flex w-full flex-col gap-3 px-5 py-5 text-sm sm:px-6 md:px-7 md:py-7">
        <div className="space-y-1">
          <p className="font-medium">
            <Link
              to="/about"
              hash={ABOUT_NOT_OFFICIAL_SECTION_ID}
              className={LINK_CLASS_NAME}
            >
              Not an official Parliament site.
            </Link>
          </p>
          {lastCheckedDate !== null && (
            <p
              className={cn(
                'text-muted-foreground print:hidden',
                refresh.isLoading && 'invisible'
              )}
              aria-hidden={refresh.isLoading || undefined}
            >
              Last checked for new sittings {formatSittingDate(lastCheckedDate)}
              .
            </p>
          )}
        </div>
      </div>
    </footer>
  )
}
