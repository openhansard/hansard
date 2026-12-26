import { Skeleton } from '@/components/ui/skeleton'
import {
  CHART_GRID_CLASS_NAME,
  CHART_TRACK_CLASS_NAME,
} from '@/constants/constants'
import type { OfficeChartLabelFit } from '@/lib/officeChart'
import { OfficeChartLabelAlign } from '@/lib/officeChart'
import { cn } from '@/lib/utils'
import type { CSSProperties, RefObject } from 'react'

const AXIS_LABEL_CLASS_NAME = 'absolute top-0.5 whitespace-nowrap'
const PARLIAMENT_AXIS_TITLE = 'Parliament'

interface ChartParliamentAxisProps {
  title?: string
  labels: string[]
  accessibleLabels?: string[]
  trackRef: RefObject<HTMLDivElement | null>
  fits: OfficeChartLabelFit[] | undefined
  isLoading?: boolean
  titleClassName?: string
}

function getLabelStyle(
  index: number,
  columnCount: number,
  fit: OfficeChartLabelFit | undefined
): CSSProperties {
  if (fit?.align === OfficeChartLabelAlign.START) return { left: 0 }
  if (fit?.align === OfficeChartLabelAlign.END) return { right: 0 }
  return { left: `${((index + 0.5) / columnCount) * 100}%` }
}

export function ChartParliamentAxis({
  title = PARLIAMENT_AXIS_TITLE,
  labels,
  accessibleLabels,
  trackRef,
  fits,
  isLoading = false,
  titleClassName,
}: ChartParliamentAxisProps) {
  return (
    <div className={CHART_GRID_CLASS_NAME}>
      <div
        className={cn(
          'text-muted-foreground col-[1/3] text-[13px] leading-5 @max-[480px]:col-1',
          titleClassName
        )}
      >
        {title}
      </div>
      <div
        ref={trackRef}
        className={cn(
          CHART_TRACK_CLASS_NAME,
          'text-muted-foreground h-[22px] overflow-hidden text-[13px] leading-5'
        )}
      >
        {labels.length === 0 && isLoading && (
          <Skeleton className="absolute top-0.5 left-1/2 my-0.5 h-4 w-5 -translate-x-1/2" />
        )}
        {labels.map((label, index) => {
          const fit = fits?.[index]
          const accessibleLabel = accessibleLabels?.[index]
          const hasAccessibleLabel =
            accessibleLabel !== undefined && accessibleLabel !== label
          return (
            <span
              key={label}
              style={getLabelStyle(index, labels.length, fit)}
              className={cn(
                AXIS_LABEL_CLASS_NAME,
                fit?.align === OfficeChartLabelAlign.CENTRE &&
                  '-translate-x-1/2',
                !fit?.isVisible && 'invisible'
              )}
            >
              {hasAccessibleLabel ? (
                <>
                  <span aria-hidden="true">{label}</span>
                  <span className="sr-only">{accessibleLabel}</span>
                </>
              ) : (
                label
              )}
            </span>
          )
        })}
      </div>
    </div>
  )
}
