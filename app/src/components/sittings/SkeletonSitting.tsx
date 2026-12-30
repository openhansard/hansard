import { SkeletonInline } from '@/components/layout/SkeletonInline'
import { SkeletonPageHeader } from '@/components/layout/SkeletonPageHeader'
import { SkeletonSource } from '@/components/layout/SkeletonSource'
import { BreadcrumbSitting } from '@/components/sittings/BreadcrumbSitting'
import { TextAttendanceRowLabel } from '@/components/sittings/TextAttendanceRowLabel'
import { Skeleton } from '@/components/ui/skeleton'
import {
  SECTION_HEADING_CLASS_NAME,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { AttendanceRowKey } from '@/constants/sittings/enums'
import { cn } from '@/lib/utils'

// Runs of ten squares for the Present and Absent rows, near a recent sitting's 90 present and 20 absent
const ATTENDANCE_ROW_RUN_COUNTS = [9, 2]

const ATTENDANCE_ROW_KEYS = [AttendanceRowKey.PRESENT, AttendanceRowKey.ABSENT]

const NEIGHBOUR_COUNT = 2

const REPORT_RUN_LINE_WIDTHS = [
  ['w-3/5'],
  ['w-4/5', 'w-2/3', 'w-3/4', 'w-1/2', 'w-3/5'],
  ['w-2/3', 'w-1/2', 'w-3/4'],
]

interface SkeletonSittingProps {
  hasStartTime: boolean
  canListMinutes: boolean
}

export function SkeletonSitting({
  hasStartTime,
  canListMinutes,
}: SkeletonSittingProps) {
  return (
    <div className="min-h-screen max-w-[70ch] space-y-8">
      <SkeletonPageHeader
        descriptionLineCount={0}
        breadcrumb={
          <BreadcrumbSitting
            target={undefined}
            name={<Skeleton className="h-4 w-28" />}
          />
        }
        title={
          <>
            Sitting of <SkeletonInline className="h-6 w-44 lg:h-7" />
          </>
        }
        description={
          <div className="flex flex-wrap gap-x-5">
            {hasStartTime && (
              <div className="basis-full">
                <Skeleton className="my-0.5 h-5 w-36" />
              </div>
            )}
            <div
              className={cn('w-full', !canListMinutes && 'min-[32rem]:w-auto')}
            >
              <Skeleton className="my-0.5 h-5 w-full min-[32rem]:w-110" />
              <Skeleton className="my-0.5 h-5 w-2/3 min-[32rem]:hidden" />
            </div>
            <span className={UNDERLINED_LINK_CLASS_NAME}>source</span>
          </div>
        }
      />
      <div className="space-y-4">
        <h2 className={SECTION_HEADING_CLASS_NAME}>Attendance</h2>
        <div className="@container min-w-0">
          <div className="bg-card border-separator rounded-lg border px-3 py-3 @lg:px-4">
            <div className="grid gap-y-3 @lg:grid-cols-[fit-content(15rem)_minmax(0,1fr)_auto_1rem] @lg:gap-x-4 @lg:gap-y-2">
              {ATTENDANCE_ROW_RUN_COUNTS.map((runCount, rowIndex) => (
                <div
                  key={rowIndex}
                  className="grid items-start text-sm leading-5 @max-lg:grid-cols-[minmax(0,1fr)_auto_1rem] @max-lg:gap-x-3 @max-lg:gap-y-1.5 @lg:col-span-full @lg:grid-cols-subgrid"
                >
                  <span className="col-start-1 row-start-1 min-w-0">
                    <TextAttendanceRowLabel
                      rowKey={ATTENDANCE_ROW_KEYS[rowIndex]}
                    />
                  </span>
                  <div className="col-span-3 col-start-1 row-start-2 flex flex-wrap gap-x-1.5 gap-y-0.5 @lg:col-span-1 @lg:col-start-2 @lg:row-start-1 @lg:pt-1.5">
                    {Array.from({ length: runCount }, (_, runIndex) => (
                      <Skeleton
                        key={runIndex}
                        className="h-2 w-24.5 rounded-xs"
                      />
                    ))}
                  </div>
                  <Skeleton className="col-start-2 row-start-1 my-0.5 h-4 w-6 @lg:col-start-3" />
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
      <div className="space-y-2">
        <div className="flex min-h-8 items-center">
          <h2 className={SECTION_HEADING_CLASS_NAME}>Reports</h2>
        </div>
        <div className="space-y-4">
          {REPORT_RUN_LINE_WIDTHS.map((lineWidths, runIndex) => (
            <div key={runIndex}>
              <Skeleton className="mb-1 h-5 w-32" />
              <div className="space-y-2 pl-5">
                {lineWidths.map((lineWidth, lineIndex) => (
                  <Skeleton key={lineIndex} className={cn('h-5', lineWidth)} />
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
      <div className="grid gap-5 sm:grid-cols-2 sm:gap-8 print:hidden">
        {Array.from({ length: NEIGHBOUR_COUNT }, (_, neighbourIndex) => (
          <div key={neighbourIndex}>
            <Skeleton className="h-5 w-24" />
            <Skeleton className="h-5 w-32" />
          </div>
        ))}
      </div>
      <SkeletonSource sittingDate={undefined} />
    </div>
  )
}
