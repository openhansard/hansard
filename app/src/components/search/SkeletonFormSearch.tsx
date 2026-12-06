import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'

const FILTER_WIDTHS = ['sm:w-72', 'sm:w-56', 'sm:w-44', 'sm:w-44', 'sm:w-44']

export function SkeletonFormSearch() {
  return (
    <div className="flex flex-wrap items-end gap-4">
      <div className="flex w-full flex-col gap-4 md:flex-row md:items-start">
        <div className="flex flex-1 flex-col gap-2">
          <div className="flex h-6 items-center gap-1">
            <Skeleton className="h-3.5 w-24" />
          </div>
          <Skeleton className="h-9 w-full" />
        </div>
        <div className="hidden w-full flex-col gap-2 min-[32rem]:flex md:w-72">
          <div className="flex h-6 items-center">
            <Skeleton className="h-3.5 w-14" />
          </div>
          <Skeleton className="h-9 w-full" />
        </div>
        <div className="hidden w-full flex-col gap-2 min-[32rem]:flex md:w-56">
          <div className="flex h-6 items-center gap-1">
            <Skeleton className="h-3.5 w-24" />
          </div>
          <Skeleton className="h-9 w-full" />
        </div>
        <div className="hidden w-full flex-col gap-2 min-[32rem]:flex md:w-56">
          <div className="flex h-6 items-center">
            <Skeleton className="h-3.5 w-16" />
          </div>
          <Skeleton className="h-9 w-full" />
        </div>
      </div>
      <div className="flex w-full gap-2 min-[32rem]:hidden">
        <Skeleton className="h-9 flex-1" />
        <Skeleton className="h-9 flex-1" />
      </div>
      {FILTER_WIDTHS.map((filterWidth, index) => (
        <div
          key={index}
          className={cn(
            'hidden w-full flex-col gap-2 min-[32rem]:flex',
            filterWidth
          )}
        >
          <Skeleton className="h-3.5 w-20" />
          <Skeleton className="h-9 w-full" />
        </div>
      ))}
      <Skeleton className="hidden h-9 w-20 min-[32rem]:block" />
    </div>
  )
}
