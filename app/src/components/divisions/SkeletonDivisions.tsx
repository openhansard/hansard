import { SkeletonReportRows } from '@/components/reports/SkeletonReportRows'
import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'

const FILTER_WIDTHS = ['sm:w-64', 'sm:w-56', 'sm:w-56', 'sm:w-56']

export function SkeletonDivisions() {
  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4">
        <div className="flex max-w-md flex-col gap-2">
          <Skeleton className="h-4 w-12" />
          <Skeleton className="h-9 w-full" />
        </div>
        <div className="flex w-full gap-2 min-[32rem]:hidden">
          <Skeleton className="h-9 flex-1" />
          <Skeleton className="h-9 flex-1" />
        </div>
        <div className="hidden flex-wrap items-end gap-4 min-[32rem]:flex">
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
      </div>
      <div className="space-y-2">
        <Skeleton className="h-6 w-32" />
        <SkeletonReportRows />
      </div>
    </div>
  )
}
