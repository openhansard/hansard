import { Skeleton } from '@/components/ui/skeleton'

const NEIGHBOUR_COUNT = 2

export function SkeletonReportEnd() {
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
      <div className="border-separator space-y-1 border-t pt-4">
        <Skeleton className="h-5 w-48" />
        <Skeleton className="h-5 w-64 print:hidden" />
      </div>
    </div>
  )
}
