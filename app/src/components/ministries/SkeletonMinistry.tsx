import { SkeletonPageHeader } from '@/components/layout/SkeletonPageHeader'
import { Skeleton } from '@/components/ui/skeleton'

const LANE_COUNT = 3
const LANE_ROW_COUNT = 2

export function SkeletonMinistry() {
  return (
    <div className="space-y-8">
      <SkeletonPageHeader hasDescription={false} />
      <div className="space-y-2">
        <Skeleton className="h-5 w-full" />
        {Array.from({ length: LANE_COUNT }, (_, laneIndex) => (
          <div
            key={laneIndex}
            className="border-separator space-y-2 border-t py-2"
          >
            {Array.from({ length: LANE_ROW_COUNT }, (_, rowIndex) => (
              <Skeleton key={rowIndex} className="h-5 w-full" />
            ))}
          </div>
        ))}
      </div>
    </div>
  )
}
