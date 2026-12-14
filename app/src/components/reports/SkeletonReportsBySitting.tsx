import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'

const SITTING_RUN_LINE_WIDTHS = [
  [['w-4/5', 'w-2/3', 'w-3/4'], ['w-3/5']],
  [['w-2/3', 'w-1/2', 'w-3/4', 'w-3/5']],
]

export function SkeletonReportsBySitting() {
  return (
    <div className="space-y-8">
      {SITTING_RUN_LINE_WIDTHS.map((runs, sittingIndex) => (
        <div key={sittingIndex} className="space-y-2">
          <Skeleton className="h-7 w-40" />
          <div className="space-y-4">
            {runs.map((lineWidths, runIndex) => (
              <div key={runIndex}>
                {runs.length > 1 && <Skeleton className="mb-1 h-5 w-32" />}
                <div className="space-y-2 pl-5">
                  {lineWidths.map((lineWidth, lineIndex) => (
                    <Skeleton
                      key={lineIndex}
                      className={cn('h-5', lineWidth)}
                    />
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}
