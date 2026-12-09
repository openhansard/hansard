import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'

// The Speaker, the government, an opposition party and the Nominated Members, near most openings' rows
const ROW_SHAPES = [
  { labelWidth: 'w-16', runCount: 1 },
  { labelWidth: 'w-40', runCount: 8 },
  { labelWidth: 'w-28', runCount: 1 },
  { labelWidth: 'w-36', runCount: 1 },
]

export function SkeletonSeats() {
  return (
    <div className="@container min-w-0">
      <div className="bg-card border-separator rounded-lg border px-3 py-3 @lg:px-4">
        <div className="grid gap-y-3 @lg:grid-cols-[fit-content(15rem)_minmax(0,1fr)_auto_1rem] @lg:gap-x-4 @lg:gap-y-2">
          {ROW_SHAPES.map((shape, rowIndex) => (
            <div
              key={rowIndex}
              className="grid items-start text-sm leading-5 @max-lg:grid-cols-[minmax(0,1fr)_auto_1rem] @max-lg:gap-x-3 @max-lg:gap-y-1.5 @lg:col-span-full @lg:grid-cols-subgrid"
            >
              <Skeleton
                className={cn(
                  'col-start-1 row-start-1 my-0.5 h-4',
                  shape.labelWidth
                )}
              />
              <div className="col-span-3 col-start-1 row-start-2 flex flex-wrap gap-x-1.5 gap-y-0.5 @lg:col-span-1 @lg:col-start-2 @lg:row-start-1 @lg:pt-1.5">
                {Array.from({ length: shape.runCount }, (_, runIndex) => (
                  <Skeleton key={runIndex} className="h-2 w-24.5 rounded-xs" />
                ))}
              </div>
              <Skeleton className="col-start-2 row-start-1 my-0.5 h-4 w-6 @lg:col-start-3" />
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
