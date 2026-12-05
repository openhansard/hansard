import { SkeletonPageHeader } from '@/components/layout/SkeletonPageHeader'
import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'

const SITTING_DESCRIPTION_LINE_COUNT = 1

const SITTING_PHONE_DESCRIPTION_LINE_COUNT = 3

// Runs of ten squares for the Present and Absent rows, near a recent sitting's 90 present and 20 absent
const ATTENDANCE_ROW_RUN_COUNTS = [9, 2]

const REPORT_RUN_LINE_WIDTHS = [
  ['w-3/5'],
  ['w-4/5', 'w-2/3', 'w-3/4', 'w-1/2', 'w-3/5'],
  ['w-2/3', 'w-1/2', 'w-3/4'],
]

export function SkeletonSitting() {
  return (
    <div className="min-h-screen max-w-[70ch] space-y-8">
      <SkeletonPageHeader
        descriptionLineCount={SITTING_DESCRIPTION_LINE_COUNT}
        phoneDescriptionLineCount={SITTING_PHONE_DESCRIPTION_LINE_COUNT}
      />
      <div className="space-y-4">
        <Skeleton className="h-7 w-36 lg:h-8" />
        <div className="@container min-w-0">
          <div className="bg-card border-separator rounded-lg border px-3 py-3 @lg:px-4">
            <div className="grid gap-y-3 @lg:grid-cols-[fit-content(15rem)_minmax(0,1fr)_auto_1rem] @lg:gap-x-4 @lg:gap-y-2">
              {ATTENDANCE_ROW_RUN_COUNTS.map((runCount, rowIndex) => (
                <div
                  key={rowIndex}
                  className="grid items-start @max-lg:grid-cols-[minmax(0,1fr)_auto_1rem] @max-lg:gap-x-3 @max-lg:gap-y-1.5 @lg:col-span-full @lg:grid-cols-subgrid"
                >
                  <Skeleton className="col-start-1 row-start-1 my-0.5 h-4 w-12" />
                  <div className="col-span-3 col-start-1 row-start-2 flex flex-wrap gap-x-1.5 gap-y-0.5 @lg:col-span-1 @lg:col-start-2 @lg:row-start-1 @lg:pt-1.5">
                    {Array.from({ length: runCount }, (_, runIndex) => (
                      <Skeleton
                        key={runIndex}
                        className="h-2 w-24.5 rounded-xs"
                      />
                    ))}
                  </div>
                  <Skeleton className="col-start-2 row-start-1 my-0.5 h-4 w-6 @lg:col-start-3" />
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
      <div className="space-y-2">
        <Skeleton className="h-7 w-28 lg:h-8" />
        <div className="space-y-4">
          {REPORT_RUN_LINE_WIDTHS.map((lineWidths, runIndex) => (
            <div key={runIndex}>
              <Skeleton className="mb-1 h-5 w-32" />
              <div className="space-y-2 pl-5">
                {lineWidths.map((lineWidth, lineIndex) => (
                  <Skeleton key={lineIndex} className={cn('h-5', lineWidth)} />
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
      <div className="border-separator space-y-1 border-t pt-4">
        <Skeleton className="h-5 w-64" />
      </div>
    </div>
  )
}
