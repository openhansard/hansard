import { SkeletonReportRows } from '@/components/reports/SkeletonReportRows'
import { Skeleton } from '@/components/ui/skeleton'

export function SkeletonDivisions() {
  return (
    <div className="space-y-8">
      <div className="space-y-2">
        <Skeleton className="h-7 w-32" />
        <SkeletonReportRows hasTypeBadge={false} />
      </div>
    </div>
  )
}
