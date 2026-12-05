import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'

const REPORT_ROW_COUNT = 5

const REPORT_META_WIDTHS = ['w-28', 'w-24', 'w-16', 'w-24']

interface SkeletonReportRowsProps {
  hasTypeBadge?: boolean
  hasQuestionLine?: boolean
}

export function SkeletonReportRows({
  hasTypeBadge = true,
  hasQuestionLine = false,
}: SkeletonReportRowsProps) {
  return (
    <ol>
      {Array.from({ length: REPORT_ROW_COUNT }, (_, index) => (
        <li
          key={index}
          className="border-separator flex flex-col gap-1 border-b py-3 last:border-b-0"
        >
          <Skeleton className="h-6 w-full max-w-md" />
          {hasQuestionLine && <Skeleton className="h-5 w-full max-w-sm" />}
          <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
            {REPORT_META_WIDTHS.map((metaWidth, metaIndex) => (
              <Skeleton
                key={metaIndex}
                className={cn(hasTypeBadge ? 'h-5.5' : 'h-5', metaWidth)}
              />
            ))}
          </div>
        </li>
      ))}
    </ol>
  )
}
