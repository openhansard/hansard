import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import type { PersonPrintedRangesMembershipData } from '@/api/people/getPersonPrintedRanges'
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
import type { CSSProperties, PointerEvent } from 'react'
import {
  Fragment,
  useEffect,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
} from 'react'

const BAR_SELECTOR = '[data-office-bar]'
const BAR_HALF_HEIGHT_PIXELS = 5
const TOOLTIP_GAP_PIXELS = 6
const TOOLTIP_BELOW_OFFSET_PIXELS = 16
const MOUSE_POINTER_TYPE = 'mouse'

const GRID_CLASS_NAME =
  'grid grid-cols-[11rem_11rem_minmax(0,1fr)] @max-[480px]:grid-cols-[9rem_minmax(0,1fr)]'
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

interface OfficeChartActiveBar {
  key: string
  chartRange: OfficeChartRange
  element: HTMLElement
  clientX: number
}

interface ChartOfficesBarProps {
  barKey: string
  chartRange: OfficeChartRange
  span: OfficeChartBarSpan
  isActive: boolean
  onShow: (activeBar: OfficeChartActiveBar) => void
  onMove: (element: HTMLElement, clientX: number) => void
  onHide: () => void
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

function ChartOfficesBar({
  barKey,
  chartRange,
  span,
  isActive,
  onShow,
  onMove,
  onHide,
}: ChartOfficesBarProps) {
  const { title, period, parliament, sittings } =
    getOfficeChartRangeText(chartRange)

  function showTooltip(event: PointerEvent<HTMLSpanElement>) {
    onShow({
      key: barKey,
      chartRange,
      element: event.currentTarget,
      clientX: event.clientX,
    })
  }

  function moveTooltip(event: PointerEvent<HTMLSpanElement>) {
    if (event.pointerType === MOUSE_POINTER_TYPE) {
      onMove(event.currentTarget, event.clientX)
    }
  }

  function hideTooltip(event: PointerEvent<HTMLSpanElement>) {
    if (event.pointerType === MOUSE_POINTER_TYPE) onHide()
  }

  return (
    <span
      data-office-bar
      role="img"
      aria-label={`${title}. ${period}, ${parliament}, ${sittings}`}
      style={{ left: `${span.left}%`, width: `${span.width}%` }}
      className={cn(
        'before:bg-chart-bar hover:before:bg-chart-bar-hover absolute inset-y-0 min-w-2 before:absolute before:inset-x-0 before:top-1/2 before:h-2 before:-translate-y-1/2 before:rounded-xs',
        isActive && 'before:bg-chart-bar-hover'
      )}
      onPointerEnter={showTooltip}
      onPointerMove={moveTooltip}
      onPointerLeave={hideTooltip}
    />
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
  const chartRef = useRef<HTMLDivElement>(null)
  const headerTrackRef = useRef<HTMLDivElement>(null)
  const yearTrackRef = useRef<HTMLDivElement>(null)
  const tooltipRef = useRef<HTMLDivElement>(null)
  const [labelLayout, setLabelLayout] = useState<
    OfficeChartLabelLayout | undefined
  >(undefined)
  const [activeBar, setActiveBar] = useState<OfficeChartActiveBar | undefined>(
    undefined
  )

  function placeTooltip(element: HTMLElement, clientX: number) {
    const chart = chartRef.current
    const tooltip = tooltipRef.current
    if (!chart || !tooltip) return
    const chartRect = chart.getBoundingClientRect()
    const barRect = element.getBoundingClientRect()
    const left = Math.max(
      0,
      Math.min(
        clientX - chartRect.left - tooltip.offsetWidth / 2,
        chartRect.width - tooltip.offsetWidth
      )
    )
    const barTop =
      barRect.top - chartRect.top + barRect.height / 2 - BAR_HALF_HEIGHT_PIXELS
    const aboveTop = barTop - tooltip.offsetHeight - TOOLTIP_GAP_PIXELS
    tooltip.style.left = `${left}px`
    tooltip.style.top = `${aboveTop < 0 ? barTop + TOOLTIP_BELOW_OFFSET_PIXELS : aboveTop}px`
  }

  function hideTooltip() {
    setActiveBar(undefined)
  }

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

  useLayoutEffect(
    function placeActiveTooltip() {
      if (activeBar) placeTooltip(activeBar.element, activeBar.clientX)
    },
    [activeBar]
  )

  useEffect(
    function hideTooltipOnPointerDownElsewhere() {
      if (!activeBar) return

      function hideOnPointerDownElsewhere(event: globalThis.PointerEvent) {
        if (
          event.target instanceof Element &&
          event.target.closest(BAR_SELECTOR)
        ) {
          return
        }
        setActiveBar(undefined)
      }

      document.addEventListener('pointerdown', hideOnPointerDownElsewhere)
      return () =>
        document.removeEventListener('pointerdown', hideOnPointerDownElsewhere)
    },
    [activeBar]
  )

  const activeRangeText =
    activeBar && getOfficeChartRangeText(activeBar.chartRange)

  return (
    <div className="@container overflow-x-auto">
      <div
        ref={chartRef}
        className="relative isolate w-[53.5rem] @max-[480px]:w-[40.5rem]"
      >
        <div className="pointer-events-none absolute inset-y-0 right-0 left-[22rem] -z-10 @max-[480px]:left-[9rem]">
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
            <div className="col-1 row-[1/span_var(--row-count)] pr-2 text-sm leading-5 font-semibold @max-[480px]:col-span-full @max-[480px]:row-auto">
              {lane.name}
            </div>
            {lane.rows.map((row, rowIndex) => (
              <Fragment key={row.role}>
                <div className="text-muted-foreground col-2 pr-2 text-[13px] leading-5 @max-[480px]:col-1 @max-[480px]:pr-1.5 @max-[480px]:text-xs">
                  {row.role}
                </div>
                <div className={cn(TRACK_CLASS_NAME, 'min-h-5')}>
                  {row.ranges.map((chartRange, rangeIndex) => {
                    const barKey = `${laneIndex}-${rowIndex}-${rangeIndex}`
                    return (
                      <ChartOfficesBar
                        key={barKey}
                        barKey={barKey}
                        chartRange={chartRange}
                        span={getOfficeChartBarSpan(columns, chartRange.range)}
                        isActive={activeBar?.key === barKey}
                        onShow={setActiveBar}
                        onMove={placeTooltip}
                        onHide={hideTooltip}
                      />
                    )
                  })}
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
        {activeRangeText && (
          <div
            ref={tooltipRef}
            aria-hidden="true"
            className="bg-popover text-popover-foreground border-border pointer-events-none absolute z-10 flex max-w-[min(28rem,100%)] flex-col gap-0.5 rounded-md border px-2.5 py-2 text-sm shadow-md"
          >
            <span className="text-[15px]">{activeRangeText.title}</span>
            <span className="text-muted-foreground">
              {activeRangeText.period}
            </span>
            <span className="text-muted-foreground">
              {activeRangeText.parliament}
            </span>
            <span className="text-muted-foreground">
              {activeRangeText.sittings}
            </span>
          </div>
        )}
      </div>
    </div>
  )
}
