import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import type { PersonPrintedRangesMembershipData } from '@/api/people/getPersonPrintedRanges'
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import type {
  OfficeChartBarSpan,
  OfficeChartLabelFit,
  OfficeChartRange,
} from '@/lib/officeChart'
import {
  buildOfficeChartColumns,
  buildOfficeChartLanes,
  fitOfficeChartLabels,
  formatOfficeChartParliament,
  getOfficeChartBarSpan,
  getOfficeChartRangeText,
  getOfficeChartYearLabel,
  OfficeChartLabelAlign,
} from '@/lib/officeChart'
import { cn } from '@/lib/utils'
import type { CSSProperties, MouseEvent } from 'react'
import { Fragment, useLayoutEffect, useMemo, useRef, useState } from 'react'

const GRID_CLASS_NAME =
  'grid grid-cols-[11rem_12.5rem_minmax(0,1fr)] @max-[480px]:grid-cols-[12rem_minmax(0,1fr)]'
const TRACK_CLASS_NAME = 'relative col-3 @max-[480px]:col-2'
const AXIS_LABEL_CLASS_NAME = 'absolute top-0.5 whitespace-nowrap'

interface ChartOfficesProps {
  memberships: PersonPrintedRangesMembershipData[]
  billParliamentNumbers: number[]
  parliaments: ParliamentData[]
}

interface OfficeChartLabelLayout {
  parliamentFits: OfficeChartLabelFit[]
  yearLabels: string[]
  yearFits: OfficeChartLabelFit[]
}

interface ChartOfficesBarProps {
  chartRange: OfficeChartRange
  span: OfficeChartBarSpan
}

function getTextMeasurer(element: HTMLElement): (text: string) => number {
  const context = document.createElement('canvas').getContext('2d')
  const style = getComputedStyle(element)
  if (context) {
    context.font = `${style.fontWeight} ${style.fontSize} ${style.fontFamily}`
  }
  return (text) => context?.measureText(text).width ?? 0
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

function ChartOfficesBar({ chartRange, span }: ChartOfficesBarProps) {
  const [isOpen, setIsOpen] = useState<boolean>(false)
  const { title, period, parliament, sittings, note } =
    getOfficeChartRangeText(chartRange)

  function openOnClick(event: MouseEvent<HTMLButtonElement>) {
    event.preventDefault()
    setIsOpen(true)
  }

  return (
    <Tooltip open={isOpen} onOpenChange={setIsOpen}>
      <TooltipTrigger asChild>
        <button
          type="button"
          aria-label={title}
          style={{ left: `${span.left}%`, width: `${span.width}%` }}
          className={cn(
            'before:bg-chart-bar hover:before:bg-chart-bar-hover focus-visible:before:outline-ring absolute inset-y-0 min-w-2 outline-hidden before:absolute before:inset-x-0 before:top-1/2 before:h-2 before:-translate-y-1/2 before:rounded-xs focus-visible:before:outline-1 focus-visible:before:outline-offset-2 focus-visible:before:outline-solid',
            isOpen && 'before:bg-chart-bar-hover',
            note !== '' && 'z-10'
          )}
          onClick={openOnClick}
        />
      </TooltipTrigger>
      <TooltipContent
        hideWhenDetached
        aria-label={`${period}, ${parliament}, ${sittings}${note === '' ? '' : `. ${note}`}`}
        className="max-w-72 text-left"
      >
        <p className="font-medium">{title}</p>
        <p>{period}</p>
        <p>{parliament}</p>
        <p>{sittings}</p>
        {note !== '' && <p className="mt-2">{note}</p>}
      </TooltipContent>
    </Tooltip>
  )
}

export function ChartOffices({
  memberships,
  billParliamentNumbers,
  parliaments,
}: ChartOfficesProps) {
  const lanes = useMemo(() => buildOfficeChartLanes(memberships), [memberships])
  const columns = useMemo(
    () =>
      buildOfficeChartColumns(memberships, billParliamentNumbers, parliaments),
    [memberships, billParliamentNumbers, parliaments]
  )
  const headerTrackRef = useRef<HTMLDivElement>(null)
  const yearTrackRef = useRef<HTMLDivElement>(null)
  const [labelLayout, setLabelLayout] = useState<
    OfficeChartLabelLayout | undefined
  >(undefined)

  useLayoutEffect(
    function fitAxisLabels() {
      const headerTrack = headerTrackRef.current
      const yearTrack = yearTrackRef.current
      if (!headerTrack || !yearTrack) return
      const parliamentLabels = columns.map((column) =>
        formatOfficeChartParliament(column.parliamentNumber)
      )

      function fitLabels() {
        if (!headerTrack || !yearTrack) return
        const trackWidth = headerTrack.clientWidth
        const measureParliament = getTextMeasurer(headerTrack)
        const measureYear = getTextMeasurer(yearTrack)
        const yearLabels = columns.map((column) =>
          getOfficeChartYearLabel(
            column,
            trackWidth / columns.length,
            measureYear
          )
        )
        setLabelLayout({
          parliamentFits: fitOfficeChartLabels(
            parliamentLabels.map(measureParliament),
            trackWidth
          ),
          yearLabels,
          yearFits: fitOfficeChartLabels(
            yearLabels.map(measureYear),
            trackWidth
          ),
        })
      }

      fitLabels()
      void document.fonts.ready.then(fitLabels)
      const resizeObserver = new ResizeObserver(fitLabels)
      resizeObserver.observe(headerTrack)
      return () => resizeObserver.disconnect()
    },
    [columns]
  )

  return (
    <div className="@container overflow-x-auto">
      <div className="relative isolate min-w-[55rem] @max-[480px]:min-w-[43.5rem]">
        <div className="pointer-events-none absolute inset-y-0 right-0 left-[23.5rem] -z-10 @max-[480px]:left-[12rem]">
          {columns.map((column, index) =>
            index % 2 === 0 ? (
              <div
                key={column.parliamentNumber}
                className="bg-chart-shade absolute inset-y-0"
                style={{
                  left: `${(index / columns.length) * 100}%`,
                  width: `${100 / columns.length}%`,
                }}
              />
            ) : null
          )}
        </div>
        <div className={GRID_CLASS_NAME}>
          <div className="text-muted-foreground col-[1/3] text-[13px] leading-5 @max-[480px]:col-1">
            Parliament
          </div>
          <div
            ref={headerTrackRef}
            className={cn(
              TRACK_CLASS_NAME,
              'text-muted-foreground h-[22px] overflow-hidden text-[13px] leading-5'
            )}
          >
            {columns.map((column, index) => {
              const fit = labelLayout?.parliamentFits[index]
              return (
                <span
                  key={column.parliamentNumber}
                  style={getLabelStyle(index, columns.length, fit)}
                  className={cn(
                    AXIS_LABEL_CLASS_NAME,
                    fit?.align === OfficeChartLabelAlign.CENTRE &&
                      '-translate-x-1/2',
                    !fit?.isVisible && 'invisible'
                  )}
                >
                  {formatOfficeChartParliament(column.parliamentNumber)}
                </span>
              )
            })}
          </div>
        </div>
        {lanes.map((lane, laneIndex) => (
          <div
            key={lane.name}
            className={cn(GRID_CLASS_NAME, 'border-separator border-t py-0.5')}
            style={{ '--row-count': lane.rows.length } as CSSProperties}
          >
            <div
              className={cn(
                'col-1 row-[1/span_var(--row-count)] pr-2 text-sm leading-5 font-semibold @max-[480px]:col-span-full @max-[480px]:row-auto',
                lane.rows.every((row) => row.role === '') && 'col-[1/3]'
              )}
            >
              {lane.name}
            </div>
            {lane.rows.map((row, rowIndex) => (
              <Fragment key={row.role}>
                {row.role !== '' && (
                  <div className="text-muted-foreground col-2 pr-2 text-[13px] leading-5 @max-[480px]:col-1 @max-[480px]:pr-1.5 @max-[480px]:text-xs">
                    {row.role}
                  </div>
                )}
                <div className={cn(TRACK_CLASS_NAME, 'min-h-5')}>
                  {row.ranges.map((chartRange, rangeIndex) => (
                    <ChartOfficesBar
                      key={`${laneIndex}-${rowIndex}-${rangeIndex}`}
                      chartRange={chartRange}
                      span={getOfficeChartBarSpan(columns, chartRange.range)}
                    />
                  ))}
                </div>
              </Fragment>
            ))}
          </div>
        ))}
        <div className={GRID_CLASS_NAME}>
          <div
            ref={yearTrackRef}
            className={cn(
              TRACK_CLASS_NAME,
              'text-muted-foreground h-5 overflow-hidden text-xs leading-4'
            )}
          >
            {columns.map((column, index) => {
              const fit = labelLayout?.yearFits[index]
              return (
                <span
                  key={column.parliamentNumber}
                  style={getLabelStyle(index, columns.length, fit)}
                  className={cn(
                    AXIS_LABEL_CLASS_NAME,
                    fit?.align === OfficeChartLabelAlign.CENTRE &&
                      '-translate-x-1/2',
                    !fit?.isVisible && 'invisible'
                  )}
                >
                  {labelLayout?.yearLabels[index]}
                </span>
              )
            })}
          </div>
        </div>
      </div>
    </div>
  )
}
