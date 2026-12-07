import { SkeletonSource } from '@/components/layout/SkeletonSource'
import { Skeleton } from '@/components/ui/skeleton'

const NEIGHBOUR_COUNT = 2

interface SkeletonReportEndProps {
  sittingDate: string
}

export function SkeletonReportEnd({ sittingDate }: SkeletonReportEndProps) {
  return (
    <div className="space-y-8">
      <div className="grid gap-5 sm:grid-cols-2 sm:gap-8 print:hidden">
        {Array.from({ length: NEIGHBOUR_COUNT }, (_, neighbourIndex) => (
          <div key={neighbourIndex}>
            <Skeleton className="h-5 w-24" />
            <Skeleton className="h-5 w-3/4" />
          </div>
        ))}
      </div>
      <SkeletonSource sittingDate={sittingDate} />
    </div>
  )
}
