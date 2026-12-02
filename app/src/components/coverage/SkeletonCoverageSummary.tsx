import { Skeleton } from '@/components/ui/skeleton'
import {
  COVERAGE_SUMMARY_GRID_CLASS_NAME,
  COVERAGE_SUMMARY_TEMPLATES,
} from '@/constants/coverage/constants'

const FULL_LINE_COUNT = 3

export function SkeletonCoverageSummary() {
  return (
    <div className={COVERAGE_SUMMARY_GRID_CLASS_NAME}>
      {COVERAGE_SUMMARY_TEMPLATES.map(({ language }) => (
        <div key={language} className="space-y-2 py-1">
          {Array.from({ length: FULL_LINE_COUNT }, (_, index) => (
            <Skeleton key={index} className="h-4 w-full" />
          ))}
          <Skeleton className="h-4 w-1/2" />
        </div>
      ))}
    </div>
  )
}
