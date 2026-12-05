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

const SKELETON_COLUMN_COUNT = 15
const SKELETON_PARTY_LANE_COUNT = 2
const SKELETON_OFFICE_LANE_COUNT = 3
const SKELETON_BAR_LEFT_PERCENT = 20
const SKELETON_BAR_WIDTH_PERCENT = 35
const SKELETON_COUNT_ROW_GROUPS = [3, 2]
const COUNT_ROW_CLASS_NAME = cn(CHART_GRID_CLASS_NAME, 'py-0.5')
const COUNT_ROW_LABEL_CLASS_NAME = 'col-[1/3] pr-2 @max-[480px]:col-1'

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

export function SkeletonChartLane() {
  return (
    <div
      className={CHART_LANE_CLASS_NAME}
      style={{ '--row-count': 1 } as CSSProperties}
    >
      <div className={CHART_LANE_NAME_CLASS_NAME}>
        <Skeleton className="h-5 w-20" />
      </div>
      <div className={CHART_LANE_ROW_LABEL_CLASS_NAME}>
        <Skeleton className="h-5 w-24" />
      </div>
      <div className={cn(CHART_TRACK_CLASS_NAME, 'h-5')}>
        <Skeleton
          className="absolute inset-y-0 h-5"
          style={{
            left: `${SKELETON_BAR_LEFT_PERCENT}%`,
            width: `${SKELETON_BAR_WIDTH_PERCENT}%`,
          }}
        />
      </div>
    </div>
  )
}

function renderHeading(isFirst: boolean) {
  return (
    <div className={cn('sticky left-0 w-fit pb-2', !isFirst && 'pt-6')}>
      <Skeleton className="h-7 w-48 lg:h-8" />
    </div>
  )
}

function renderLanes(count: number) {
  return Array.from({ length: count }, (_, index) => (
    <SkeletonChartLane key={index} />
  ))
}

export function SkeletonPersonRecord() {
  return (
    <SkeletonChartFrame>
      {renderHeading(true)}
      <SkeletonChartAxis />
      {renderLanes(SKELETON_PARTY_LANE_COUNT)}
      {renderHeading(false)}
      {renderLanes(SKELETON_OFFICE_LANE_COUNT)}
      {renderHeading(false)}
      <div className="border-separator border-t pt-1">
        {SKELETON_COUNT_ROW_GROUPS.map((rowCount, groupIndex) => (
          <div key={groupIndex} className={cn(groupIndex > 0 && 'mt-3')}>
            {Array.from({ length: rowCount }, (_, rowIndex) => (
              <div key={rowIndex} className={COUNT_ROW_CLASS_NAME}>
                <div className={COUNT_ROW_LABEL_CLASS_NAME}>
                  <Skeleton className="h-5 w-24" />
                </div>
                <div className={CHART_TRACK_CLASS_NAME}>
                  <Skeleton className="h-5 w-full" />
                </div>
              </div>
            ))}
          </div>
        ))}
      </div>
    </SkeletonChartFrame>
  )
}
