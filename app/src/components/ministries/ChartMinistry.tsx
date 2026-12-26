import type {
  GetMinistryResponse,
  MinistryPrintedNameData,
} from '@/api/offices/getMinistry'
import type {
  LegislativeAssemblyData,
  ParliamentData,
} from '@/api/parliaments/getAllParliaments'
import { ChartAssemblyHeading } from '@/components/layout/ChartAssemblyHeading'
import { ChartColumnShades } from '@/components/layout/ChartColumnShades'
import { ChartParliamentAxis } from '@/components/layout/ChartParliamentAxis'
import { ChartRecordBar } from '@/components/layout/ChartRecordBar'
import {
  CHART_LANE_CLASS_NAME,
  CHART_LANE_NAME_CLASS_NAME,
  CHART_LANE_ROW_LABEL_CLASS_NAME,
  CHART_TRACK_CLASS_NAME,
  PHONE_MEDIA_QUERY,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { PRINTED_AS_LANE_LABEL } from '@/constants/ministries/constants'
import { useFitChartAxisLabels } from '@/hooks/useFitChartAxisLabels'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import {
  formatLegislativeAssembly,
  formatParliament,
  formatParliamentRuns,
} from '@/lib/format'
import { findLegislativeAssembly } from '@/lib/legislativeAssemblies'
import {
  buildMinistryChartLanes,
  buildMinistryChartYearLabels,
  formatMinistryNamePeriod,
  formatMinistryRenameLine,
  formatMinistrySourceLine,
  getMinistryNameParliamentNumbers,
} from '@/lib/ministries'
import type { OfficeChartBarSpan, OfficeChartColumn } from '@/lib/officeChart'
import {
  buildOfficeChartBars,
  buildOfficeChartColumns,
  formatOfficeChartParliament,
  getOfficeChartColumnKey,
  getOfficeChartMergedText,
  getOfficeChartPercent,
  getOfficeChartRangeText,
} from '@/lib/officeChart'
import { scrollAgainWhenFontsLoad } from '@/lib/scrollAgain'
import { buildPersonSlug, cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { CSSProperties } from 'react'
import { Fragment, useEffect, useLayoutEffect, useMemo, useRef } from 'react'

const NO_AXIS_TITLE = ''

// Rows sit 24 px apart, so a short bar meets WCAG 2.5.8's spacing test
// against the rows above and below.
const ROW_TRACK_CLASS_NAME = cn(CHART_TRACK_CLASS_NAME, 'min-h-6')
// On a phone the names stay in view while the bars scroll. They sit above
// ChartRecordBar's z-10 on a bar with a note.
const PINNED_CLASS_NAME =
  '@max-[480px]:bg-background @max-[480px]:sticky @max-[480px]:left-0 @max-[480px]:z-20'
// Undoes the chart's scroll padding for a name, so reaching one doesn't move
// the bars.
const PINNED_SCROLL_CLASS_NAME =
  '@max-[480px]:-scroll-ml-48 @max-[480px]:scroll-mr-48'
const ROW_LABEL_CLASS_NAME = cn(
  CHART_LANE_ROW_LABEL_CLASS_NAME,
  PINNED_CLASS_NAME,
  PINNED_SCROLL_CLASS_NAME,
  'leading-6'
)
const LANE_NAME_CLASS_NAME = cn(
  CHART_LANE_NAME_CLASS_NAME,
  'pt-0.5 @max-[480px]:sticky @max-[480px]:left-0 @max-[480px]:justify-self-start'
)

// A linked speech's fading tint, in a search match's shape, pulled back so
// the names stay lined up.
const MARKED_NAME_CLASS_NAME =
  '-mx-0.5 rounded-xs px-0.5 bg-accent animate-linked-speech-fade'

interface ChartMinistryProps {
  ministry: GetMinistryResponse
  parliaments: ParliamentData[]
  legislativeAssemblies: LegislativeAssemblyData[]
  markedPersonId: number | undefined
}

function getPrintedNameBarSpan(
  columns: OfficeChartColumn[],
  printedName: MinistryPrintedNameData
): OfficeChartBarSpan {
  const left = getOfficeChartPercent(columns, printedName.first_sitting_date)
  const right = getOfficeChartPercent(columns, printedName.last_sitting_date)
  return { left, width: Math.max(right - left, 0) }
}

function getPrintedNameLines(
  printedName: MinistryPrintedNameData,
  parliaments: ParliamentData[]
): string[] {
  const parliamentLine = formatParliamentRuns(
    getMinistryNameParliamentNumbers(printedName, parliaments)
  )
  const { renamed_to: renamedTo } = printedName
  if (renamedTo === null) {
    return [formatMinistryNamePeriod(printedName), parliamentLine]
  }
  return [
    formatMinistryNamePeriod(printedName),
    parliamentLine,
    formatMinistryRenameLine(renamedTo),
    formatMinistrySourceLine(renamedTo.source_title),
  ]
}

export function ChartMinistry({
  ministry,
  parliaments,
  legislativeAssemblies,
  markedPersonId,
}: ChartMinistryProps) {
  const memberships = useMemo(
    () => ministry.holders.flatMap((holder) => holder.memberships),
    [ministry.holders]
  )
  const columns = useMemo(
    () =>
      buildOfficeChartColumns(
        memberships,
        memberships.map((membership) =>
          getOfficeChartColumnKey(
            membership.parliament_number,
            membership.legislative_assembly_election_year
          )
        ),
        parliaments,
        legislativeAssemblies
      ),
    [memberships, parliaments, legislativeAssemblies]
  )
  const lanes = useMemo(
    () => buildMinistryChartLanes(ministry.holders, ministry.name),
    [ministry.holders, ministry.name]
  )
  const parliamentLabels = useMemo(
    () =>
      columns.map((column) =>
        formatOfficeChartParliament(
          column.parliamentNumber,
          column.legislativeAssemblyElectionYear
        )
      ),
    [columns]
  )
  const parliamentAccessibleLabels = useMemo(
    () =>
      columns.map((column, index) => {
        if (column.legislativeAssemblyElectionYear === null) {
          return formatParliament(column.parliamentNumber)
        }
        const legislativeAssembly = findLegislativeAssembly(
          legislativeAssemblies,
          column.legislativeAssemblyElectionYear
        )
        return legislativeAssembly === undefined
          ? parliamentLabels[index]
          : formatLegislativeAssembly(legislativeAssembly)
      }),
    [columns, legislativeAssemblies, parliamentLabels]
  )
  const yearLabels = useMemo(
    () =>
      buildMinistryChartYearLabels(columns, parliaments, legislativeAssemblies),
    [columns, parliaments, legislativeAssemblies]
  )
  const {
    trackRef: parliamentTrackRef,
    fits: parliamentFits,
    trackWidth,
  } = useFitChartAxisLabels(parliamentLabels)
  const { trackRef: yearTrackRef, fits: yearFits } =
    useFitChartAxisLabels(yearLabels)
  const firstMarkedLaneRole = useMemo(
    () =>
      lanes.find((lane) =>
        lane.rows.some((row) => row.holder.person_id === markedPersonId)
      )?.role,
    [lanes, markedPersonId]
  )
  const firstMarkedRowRef = useRef<HTMLDivElement>(null)
  const scrollerRef = useRef<HTMLDivElement>(null)
  const { isMatching: isPhone } = useMediaQuery(PHONE_MEDIA_QUERY)

  useLayoutEffect(
    function openAtNewestBarOnPhone() {
      const scroller = scrollerRef.current
      if (!isPhone || scroller === null) return
      // A linked person may have left long ago, so open at their last bar.
      const markedBar =
        firstMarkedRowRef.current?.nextElementSibling?.lastElementChild
      const newestBarRight =
        markedBar?.getBoundingClientRect().right ??
        scroller.getBoundingClientRect().left + scroller.scrollWidth
      scroller.scrollLeft +=
        newestBarRight - scroller.getBoundingClientRect().right
    },
    [isPhone]
  )

  useEffect(function scrollToFirstMarkedRow() {
    const markedRow = firstMarkedRowRef.current
    if (markedRow === null) return
    // Unlike a linked speech, scroll only when the row is not on the first
    // screen, so the page title stays in view.
    if (markedRow.getBoundingClientRect().bottom <= window.innerHeight) return
    markedRow.scrollIntoView()
    return scrollAgainWhenFontsLoad({
      fontsReady: document.fonts.ready,
      getScrollY: () => window.scrollY,
      scroll: () => markedRow.scrollIntoView(),
    })
  }, [])

  function renderPrintedAsLane() {
    if (ministry.names.length < 2) return null
    return (
      <div
        className={CHART_LANE_CLASS_NAME}
        style={{ '--row-count': ministry.names.length } as CSSProperties}
      >
        <div className={LANE_NAME_CLASS_NAME}>{PRINTED_AS_LANE_LABEL}</div>
        {ministry.names.map((printedName) => {
          const span = getPrintedNameBarSpan(columns, printedName)
          return (
            <Fragment
              key={`${printedName.name}-${printedName.first_sitting_date}`}
            >
              <div
                className={cn(ROW_LABEL_CLASS_NAME, 'text-muted-foreground')}
              >
                {printedName.name}
              </div>
              <div className={ROW_TRACK_CLASS_NAME}>
                <ChartRecordBar
                  style={{ left: `${span.left}%`, width: `${span.width}%` }}
                  label={printedName.name}
                  title={printedName.name}
                  lines={getPrintedNameLines(printedName, parliaments)}
                  note=""
                />
              </div>
            </Fragment>
          )
        })}
      </div>
    )
  }

  function renderRoleLanes() {
    return lanes.map((lane) => (
      <div
        key={lane.role}
        className={CHART_LANE_CLASS_NAME}
        style={{ '--row-count': lane.rows.length } as CSSProperties}
      >
        <div className={LANE_NAME_CLASS_NAME}>{lane.label}</div>
        {lane.rows.map((row) => (
          <Fragment key={row.holder.person_id}>
            <div
              ref={
                row.holder.person_id === markedPersonId &&
                lane.role === firstMarkedLaneRole
                  ? firstMarkedRowRef
                  : undefined
              }
              className={cn(ROW_LABEL_CLASS_NAME, 'scroll-mt-24')}
            >
              <Link
                to="/people/$personSlug"
                params={{
                  personSlug: buildPersonSlug(
                    row.holder.person_id,
                    row.holder.person_slug
                  ),
                }}
                className={cn(
                  UNDERLINED_LINK_CLASS_NAME,
                  PINNED_SCROLL_CLASS_NAME,
                  row.holder.person_id === markedPersonId &&
                    MARKED_NAME_CLASS_NAME
                )}
              >
                {row.holder.name}
              </Link>
            </div>
            <div className={ROW_TRACK_CLASS_NAME}>
              {buildOfficeChartBars(columns, row.chartRanges, trackWidth).map(
                ({ span, chartRanges }, barIndex) => {
                  const style = {
                    left: `${span.left}%`,
                    width: `${span.width}%`,
                  }
                  const key = `${row.holder.person_id}-${barIndex}`
                  if (chartRanges.length === 1) {
                    const { title, period, parliament, sittings, note } =
                      getOfficeChartRangeText(chartRanges[0])
                    return (
                      <ChartRecordBar
                        key={key}
                        style={style}
                        label={`${row.holder.name}, ${title}, ${period}`}
                        title={row.holder.name}
                        lines={[title, period, parliament, sittings]}
                        note={note}
                        isOffice
                      />
                    )
                  }
                  const { label, parliaments, printings, note } =
                    getOfficeChartMergedText(chartRanges)
                  return (
                    <ChartRecordBar
                      key={key}
                      style={style}
                      label={label}
                      title={row.holder.name}
                      lines={[parliaments]}
                      printings={printings}
                      note={note}
                      isOffice
                    />
                  )
                }
              )}
            </div>
          </Fragment>
        ))}
      </div>
    ))
  }

  return (
    <div
      ref={scrollerRef}
      // The padding scrolls a bar the keyboard reaches clear of the pinned names
      className={cn('@container overflow-x-auto', isPhone && 'scroll-pl-48')}
    >
      <div
        className="max-w-[calc(23.5rem+var(--column-count)*5rem)] min-w-[min(55rem,calc(23.5rem+var(--column-count)*5rem))] @max-[480px]:max-w-[calc(12rem+var(--column-count)*5rem)] @max-[480px]:min-w-[calc(12rem+var(--column-count)*3.5rem)]"
        style={{ '--column-count': columns.length } as CSSProperties}
      >
        <div className="relative isolate">
          <ChartColumnShades
            columns={columns}
            className="left-[23.5rem] @max-[480px]:left-[12rem]"
          />
          {/* Hides the shades behind the names where a row has gaps */}
          <div className="pointer-events-none absolute inset-0 -z-10 hidden @max-[480px]:block">
            <div className="bg-background sticky left-0 h-full w-48" />
          </div>
          <ChartAssemblyHeading
            columns={columns}
            spacerClassName={PINNED_CLASS_NAME}
          />
          <ChartParliamentAxis
            titleClassName={PINNED_CLASS_NAME}
            labels={parliamentLabels}
            accessibleLabels={parliamentAccessibleLabels}
            trackRef={parliamentTrackRef}
            fits={parliamentFits}
          />
          {renderPrintedAsLane()}
          {renderRoleLanes()}
          <div className="border-separator border-t">
            <ChartParliamentAxis
              title={NO_AXIS_TITLE}
              titleClassName={PINNED_CLASS_NAME}
              labels={yearLabels}
              trackRef={yearTrackRef}
              fits={yearFits}
            />
          </div>
        </div>
      </div>
    </div>
  )
}
