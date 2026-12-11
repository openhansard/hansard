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

// A current ministry's chart runs past one screen, so the skeleton fills the
// screen and the footer stays out of view until the chart lands
export function SkeletonMinistry() {
  return (
    <div className="min-h-screen space-y-8">
      <SkeletonPageHeader
        descriptionLineCount={0}
        breadcrumb={
          <BreadcrumbMinistry name={<Skeleton className="h-4 w-40" />} />
        }
      />
      <div className="space-y-4">
        <div className="flex flex-wrap items-center justify-end gap-x-4 gap-y-2">
          <Skeleton className="h-8 w-56" />
        </div>
        <SkeletonChartFrame>
          <SkeletonChartAxis />
          {Array.from({ length: SKELETON_ROLE_LANE_COUNT }, (_, index) => (
            <SkeletonChartLane key={index} hasTallRow />
          ))}
          <div className="border-separator border-t">
            <SkeletonChartAxis title={NO_AXIS_TITLE} />
          </div>
        </SkeletonChartFrame>
      </div>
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
