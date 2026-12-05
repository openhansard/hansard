import { SkeletonPageHeader } from '@/components/layout/SkeletonPageHeader'
import { SkeletonPersonRecord } from '@/components/people/SkeletonPersonRecord'
import { SkeletonReportRows } from '@/components/reports/SkeletonReportRows'
import { Skeleton } from '@/components/ui/skeleton'

const PERSON_SUMMARY_LINE_COUNT = 2

export function SkeletonPerson() {
  return (
    <div className="space-y-8">
      <SkeletonPageHeader descriptionLineCount={PERSON_SUMMARY_LINE_COUNT} />
      <div className="space-y-4">
        <SkeletonPersonRecord />
      </div>
      <Skeleton className="h-5 w-28" />
      <section className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <Skeleton className="h-7 w-28 lg:h-8" />
          <Skeleton className="h-8 w-56" />
        </div>
        <div className="flex flex-col gap-4">
          <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
            <Skeleton className="h-[38px] w-96 max-w-full" />
            <Skeleton className="h-9 w-full sm:w-56" />
          </div>
          <SkeletonReportRows />
        </div>
      </section>
    </div>
  )
}
