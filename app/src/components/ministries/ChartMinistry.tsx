import type {
  GetMinistryResponse,
  MinistryPrintedNameData,
} from '@/api/offices/getMinistry'
import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import { ChartColumnShades } from '@/components/layout/ChartColumnShades'
import { ChartParliamentAxis } from '@/components/layout/ChartParliamentAxis'
import { ChartRecordBar } from '@/components/layout/ChartRecordBar'
import {
  CHART_GRID_CLASS_NAME,
  CHART_TRACK_CLASS_NAME,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { PRINTED_AS_LANE_LABEL } from '@/constants/ministries/constants'
import { useFitChartAxisLabels } from '@/hooks/useFitChartAxisLabels'
import { formatParliamentRuns } from '@/lib/format'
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
  buildOfficeChartColumns,
  formatOfficeChartParliament,
  getOfficeChartBarSpan,
  getOfficeChartPercent,
  getOfficeChartRangeText,
  separateOfficeChartBarSpans,
} from '@/lib/officeChart'
import { buildPersonSlug, cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { CSSProperties } from 'react'
import { Fragment, useMemo } from 'react'

const LANE_CLASS_NAME = cn(
  CHART_GRID_CLASS_NAME,
  'border-separator border-t py-0.5'
)
const LANE_NAME_CLASS_NAME =
  'col-1 row-[1/span_var(--row-count)] pr-2 text-sm leading-5 font-semibold @max-[480px]:col-span-full @max-[480px]:row-auto'
const LANE_ROW_LABEL_CLASS_NAME =
  'col-2 pr-2 text-[13px] leading-5 @max-[480px]:col-1 @max-[480px]:pr-1.5 @max-[480px]:text-xs'
const NO_AXIS_TITLE = ''

interface ChartMinistryProps {
  ministry: GetMinistryResponse
  parliaments: ParliamentData[]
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

export function ChartMinistry({ ministry, parliaments }: ChartMinistryProps) {
  const memberships = useMemo(
    () => ministry.holders.flatMap((holder) => holder.memberships),
    [ministry.holders]
  )
  const columns = useMemo(
    () =>
      buildOfficeChartColumns(
        memberships,
        memberships.map((membership) => membership.parliament_number),
        parliaments
      ),
    [memberships, parliaments]
  )
  const lanes = useMemo(
    () => buildMinistryChartLanes(ministry.holders, ministry.name),
    [ministry.holders, ministry.name]
  )
  const parliamentLabels = useMemo(
    () =>
      columns.map((column) =>
        formatOfficeChartParliament(column.parliamentNumber)
      ),
    [columns]
  )
  const yearLabels = useMemo(
    () => buildMinistryChartYearLabels(columns, parliaments),
    [columns, parliaments]
  )
  const {
    trackRef: parliamentTrackRef,
    fits: parliamentFits,
    trackWidth,
  } = useFitChartAxisLabels(parliamentLabels)
  const { trackRef: yearTrackRef, fits: yearFits } =
    useFitChartAxisLabels(yearLabels)

  function renderPrintedAsLane() {
    if (ministry.names.length < 2) return null
    return (
      <div
        className={LANE_CLASS_NAME}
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
                className={cn(
                  LANE_ROW_LABEL_CLASS_NAME,
                  'text-muted-foreground'
                )}
              >
                {printedName.name}
              </div>
              <div className={cn(CHART_TRACK_CLASS_NAME, 'min-h-5')}>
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
        className={LANE_CLASS_NAME}
        style={{ '--row-count': lane.rows.length } as CSSProperties}
      >
        <div className={LANE_NAME_CLASS_NAME}>{lane.label}</div>
        {lane.rows.map((row) => (
          <Fragment key={row.holder.person_id}>
            <div className={LANE_ROW_LABEL_CLASS_NAME}>
              <Link
                to="/people/$personSlug"
                params={{
                  personSlug: buildPersonSlug(
                    row.holder.person_id,
                    row.holder.person_slug
                  ),
                }}
                className={UNDERLINED_LINK_CLASS_NAME}
              >
                {row.holder.name}
              </Link>
            </div>
            <div className={cn(CHART_TRACK_CLASS_NAME, 'min-h-5')}>
              {separateOfficeChartBarSpans(
                row.chartRanges.map((chartRange) =>
                  getOfficeChartBarSpan(columns, chartRange.range)
                ),
                trackWidth
              ).map((span, rangeIndex) => {
                const { title, period, parliament, sittings, note } =
                  getOfficeChartRangeText(row.chartRanges[rangeIndex])
                return (
                  <ChartRecordBar
                    key={`${row.holder.person_id}-${rangeIndex}`}
                    style={{ left: `${span.left}%`, width: `${span.width}%` }}
                    label={title}
                    title={row.holder.name}
                    lines={[title, period, parliament, sittings]}
                    note={note}
                  />
                )
              })}
            </div>
          </Fragment>
        ))}
      </div>
    ))
  }

  return (
    <div className="@container overflow-x-auto">
      <div
        className="max-w-[calc(23.5rem+var(--column-count)*5rem)] min-w-[min(55rem,calc(23.5rem+var(--column-count)*5rem))] @max-[480px]:max-w-[calc(12rem+var(--column-count)*5rem)] @max-[480px]:min-w-[calc(12rem+var(--column-count)*3.5rem)]"
        style={{ '--column-count': columns.length } as CSSProperties}
      >
        <div className="relative isolate">
          <ChartColumnShades
            columns={columns}
            className="left-[23.5rem] @max-[480px]:left-[12rem]"
          />
          <ChartParliamentAxis
            labels={parliamentLabels}
            trackRef={parliamentTrackRef}
            fits={parliamentFits}
          />
          {renderPrintedAsLane()}
          {renderRoleLanes()}
          <div className="border-separator border-t">
            <ChartParliamentAxis
              title={NO_AXIS_TITLE}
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
