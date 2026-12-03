import { SkeletonReportRows } from '@/components/reports/SkeletonReportRows'
import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'

const FILTER_WIDTHS = ['sm:w-72', 'sm:w-56', 'sm:w-56']

export function SkeletonDivisions() {
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end gap-4">
        {FILTER_WIDTHS.map((filterWidth, index) => (
          <div
            key={index}
            className={cn('flex w-full flex-col gap-2', filterWidth)}
          >
            <Skeleton className="h-4 w-20" />
            <Skeleton className="h-9 w-full" />
          </div>
        ))}
        <Skeleton className="h-9 w-28" />
      </div>
      <div className="space-y-2">
        <Skeleton className="h-6 w-32" />
        <SkeletonReportRows />
      </div>
    </div>
  )
}
