import {
  SkeletonChartAxis,
  SkeletonChartFrame,
  SkeletonChartLane,
} from '@/components/layout/SkeletonChart'
import { SkeletonPageHeader } from '@/components/layout/SkeletonPageHeader'
import { BreadcrumbMinistry } from '@/components/ministries/BreadcrumbMinistry'
import { Skeleton } from '@/components/ui/skeleton'
import {
  CONTACT_EMAIL,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'

const SKELETON_ROLE_LANE_COUNT = 4

const NO_AXIS_TITLE = ''

// The skeleton fills the space between the header and the footer, so a short
// ministry keeps its footer where it was and a long one grows below the fold
export function SkeletonMinistry() {
  return (
    <div className="flex-1 space-y-8">
      <SkeletonPageHeader
        descriptionLineCount={0}
        breadcrumb={
          <BreadcrumbMinistry name={<Skeleton className="h-4 w-40" />} />
        }
      />
      <SkeletonChartFrame>
        <SkeletonChartAxis />
        {Array.from({ length: SKELETON_ROLE_LANE_COUNT }, (_, index) => (
          <SkeletonChartLane key={index} hasTallRow />
        ))}
        <div className="border-separator border-t">
          <SkeletonChartAxis title={NO_AXIS_TITLE} />
        </div>
      </SkeletonChartFrame>
      <div className="border-separator border-t pt-4">
        {CONTACT_EMAIL && (
          <p className="text-sm print:hidden">
            <span className={UNDERLINED_LINK_CLASS_NAME}>Report an error</span>
          </p>
        )}
      </div>
    </div>
  )
}
