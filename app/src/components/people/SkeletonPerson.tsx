import { SkeletonPageHeader } from '@/components/layout/SkeletonPageHeader'
import { SkeletonPersonRecord } from '@/components/people/SkeletonPersonRecord'
import { SkeletonReportRows } from '@/components/reports/SkeletonReportRows'
import { Skeleton } from '@/components/ui/skeleton'

export function SkeletonPerson() {
  return (
    <div className="space-y-8">
      <SkeletonPageHeader
        hasDescription
        belowDescription={<Skeleton className="h-5 w-40" />}
      />
      <SkeletonPersonRecord />
      <div className="space-y-4">
        <div className="flex items-center justify-between gap-2">
          <Skeleton className="h-7 w-28" />
          <Skeleton className="h-8 w-56" />
        </div>
        <Skeleton className="h-9 w-96 max-w-full" />
        <SkeletonReportRows />
      </div>
    </div>
  )
}
