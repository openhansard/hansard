import { HeadingSection } from '@/components/layout/HeadingSection'
import { PaginationInfiniteScroll } from '@/components/layout/PaginationInfiniteScroll'
import { ListReportRuns } from '@/components/reports/ListReportRuns'
import { SkeletonReportsBySitting } from '@/components/reports/SkeletonReportsBySitting'
import type { ReportType } from '@/constants/reports/enums'
import { formatSittingDate } from '@/lib/format'
import {
  getSittingHeadingId,
  getSittingsToShow,
  groupReportsBySitting,
} from '@/lib/reportSittings'
import type { ReactNode } from 'react'
import { useEffect, useEffectEvent } from 'react'

interface ListReportsBySittingProps<
  T extends {
    report_slug: string
    report_type: ReportType
    sitting_date: string
  },
> {
  reports: T[]
  hasNextPage: boolean
  isFetchingNextPage: boolean
  isFetchNextPageError: boolean
  onLoadMore: () => void
  renderLine: (report: T) => ReactNode
}

export function ListReportsBySitting<
  T extends {
    report_slug: string
    report_type: ReportType
    sitting_date: string
  },
>({
  reports,
  hasNextPage,
  isFetchingNextPage,
  isFetchNextPageError,
  onLoadMore,
  renderLine,
}: ListReportsBySittingProps<T>) {
  const isLastSittingHeldBack = hasNextPage && !isFetchNextPageError
  const sittings = getSittingsToShow(
    groupReportsBySitting(reports),
    isLastSittingHeldBack
  )
  const isWaitingForNextPage = isLastSittingHeldBack && sittings.length === 0
  const loadMore = useEffectEvent(onLoadMore)

  useEffect(
    function loadNextPageWhenNoSittingIsWhole() {
      if (isWaitingForNextPage && !isFetchingNextPage) loadMore()
    },
    [isWaitingForNextPage, isFetchingNextPage]
  )

  if (isWaitingForNextPage) return <SkeletonReportsBySitting />

  return (
    <div className="space-y-8">
      {sittings.map((sitting) => (
        <div key={sitting.sittingDate} className="space-y-2">
          <HeadingSection
            id={getSittingHeadingId(sitting.sittingDate)}
            name={formatSittingDate(sitting.sittingDate)}
            headingClassName="font-serif text-lg lg:text-xl"
            level="h3"
          />
          <ListReportRuns
            reports={sitting.reports}
            headingLevel="h4"
            renderLine={renderLine}
          />
        </div>
      ))}
      <PaginationInfiniteScroll
        hasNextPage={hasNextPage}
        isFetchingNextPage={isFetchingNextPage}
        isFetchNextPageError={isFetchNextPageError}
        onLoadMore={onLoadMore}
        loadingRows={<SkeletonReportsBySitting />}
        shownCount={reports.length}
      />
    </div>
  )
}
