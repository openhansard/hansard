import { Skeleton } from '@/components/ui/skeleton'
import {
  CHART_GRID_CLASS_NAME,
  CHART_LANE_CLASS_NAME,
  CHART_LANE_NAME_CLASS_NAME,
  CHART_LANE_ROW_LABEL_CLASS_NAME,
  CHART_TRACK_CLASS_NAME,
} from '@/constants/constants'
import { cn } from '@/lib/utils'
import type { CSSProperties, ReactNode } from 'react'

const SKELETON_BAR_LEFT_PERCENT = 20
const SKELETON_BAR_WIDTH_PERCENT = 35

const SKELETON_COLUMN_COUNT = 15

interface SkeletonChartFrameProps {
  children: ReactNode
}

export function SkeletonChartFrame({ children }: SkeletonChartFrameProps) {
  return (
    <div className="@container overflow-x-auto">
      <div
        className="max-w-[calc(23.5rem+var(--column-count)*5rem)] min-w-[min(55rem,calc(23.5rem+var(--column-count)*5rem))] @max-[480px]:max-w-[calc(12rem+var(--column-count)*5rem)] @max-[480px]:min-w-[calc(12rem+var(--column-count)*3.5rem)]"
        style={{ '--column-count': SKELETON_COLUMN_COUNT } as CSSProperties}
      >
        <div className="relative isolate">{children}</div>
      </div>
    </div>
  )
}

export function SkeletonChartAxis() {
  return (
    <div className={CHART_GRID_CLASS_NAME}>
      <div className="col-[1/3] @max-[480px]:col-1">
        <Skeleton className="h-5 w-20" />
      </div>
      <div className={cn(CHART_TRACK_CLASS_NAME, 'h-[22px]')}>
        <Skeleton className="h-5 w-full" />
      </div>
    </div>
  )
}

interface SkeletonChartLaneProps {
  hasPhoneTrack?: boolean
  // In step with ChartMinistry's 24 px rows, so the page doesn't move when it loads
  hasTallRow?: boolean
}

export function SkeletonChartLane({
  hasPhoneTrack = true,
  hasTallRow = false,
}: SkeletonChartLaneProps) {
  const phoneTrackClassName = !hasPhoneTrack && '@max-[480px]:hidden'
  return (
    <div
      className={CHART_LANE_CLASS_NAME}
      style={{ '--row-count': 1 } as CSSProperties}
    >
      <div className={cn(CHART_LANE_NAME_CLASS_NAME, hasTallRow && 'pt-0.5')}>
        <Skeleton className="h-5 w-20" />
      </div>
      <div className={cn(CHART_LANE_ROW_LABEL_CLASS_NAME, phoneTrackClassName)}>
        <Skeleton className="h-5 w-24" />
      </div>
      <div
        className={cn(
          CHART_TRACK_CLASS_NAME,
          hasTallRow ? 'h-6' : 'h-5',
          phoneTrackClassName
        )}
      >
        <Skeleton
          className="absolute inset-y-0 my-auto h-5"
          style={{
            left: `${SKELETON_BAR_LEFT_PERCENT}%`,
            width: `${SKELETON_BAR_WIDTH_PERCENT}%`,
          }}
        />
      </div>
    </div>
  )
}
