import { SkeletonPageHeader } from '@/components/layout/SkeletonPageHeader'
import { SkeletonReportRows } from '@/components/reports/SkeletonReportRows'
import { Skeleton } from '@/components/ui/skeleton'

const ATTENDANCE_ROW_COUNT = 9

export function SkeletonSitting() {
  return (
    <div className="min-h-screen space-y-8">
      <SkeletonPageHeader
        hasDescription
        belowDescription={<Skeleton className="h-5 w-24" />}
      />
      <div className="space-y-2">
        <Skeleton className="h-7 w-28" />
        <SkeletonReportRows />
      </div>
      <div className="space-y-4">
        <Skeleton className="h-7 w-36" />
        <div className="space-y-2">
          <Skeleton className="h-6 w-24" />
          <div className="gap-x-8 sm:columns-2 lg:columns-3">
            {Array.from({ length: ATTENDANCE_ROW_COUNT }, (_, index) => (
              <Skeleton
                key={index}
                className="mb-1 h-5 w-full max-w-xs break-inside-avoid"
              />
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
