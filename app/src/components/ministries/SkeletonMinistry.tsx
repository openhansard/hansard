import {
  SkeletonChartAxis,
  SkeletonChartFrame,
  SkeletonChartLane,
} from '@/components/layout/SkeletonChart'
import { SkeletonPageHeader } from '@/components/layout/SkeletonPageHeader'
import { Skeleton } from '@/components/ui/skeleton'

const SKELETON_ROLE_LANE_COUNT = 4

export function SkeletonMinistry() {
  return (
    <div className="space-y-8">
      <SkeletonPageHeader descriptionLineCount={0} />
      <SkeletonChartFrame>
        <SkeletonChartAxis />
        {Array.from({ length: SKELETON_ROLE_LANE_COUNT }, (_, index) => (
          <SkeletonChartLane key={index} hasTallRow />
        ))}
        <div className="border-separator border-t">
          <SkeletonChartAxis />
        </div>
      </SkeletonChartFrame>
      <div className="border-separator border-t pt-4">
        <Skeleton className="h-5 w-28" />
      </div>
    </div>
  )
}
