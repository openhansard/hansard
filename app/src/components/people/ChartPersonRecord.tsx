import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import type {
  ParliamentCountData,
  PersonMembershipData,
} from '@/api/people/getPerson'
import type { PersonPrintedRangesMembershipData } from '@/api/people/getPersonPrintedRanges'
import { HeadingSection } from '@/components/layout/HeadingSection'
import { DEFINED_TERM_CLASS_NAME } from '@/components/layout/PopoverDefinition'
import { TooltipDefinition } from '@/components/layout/TooltipDefinition'
import { TextPartyNoteMarker } from '@/components/people/TextPartyNoteMarker'
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import {
  ABSENCE_DEFINITION,
  NUMBER_LOCALE,
  QUESTION_DEFINITION,
} from '@/constants/constants'
import { BILL_DEFINITION } from '@/constants/people/constants'
import { isConstituency } from '@/lib/constituency'
import type {
  OfficeChartColumnSpan,
  OfficeChartLabelFit,
} from '@/lib/officeChart'
import {
  buildOfficeChartColumns,
  buildOfficeChartLanes,
  buildOfficeChartPartyLanes,
  fitOfficeChartLabels,
  formatOfficeChartParliament,
  getOfficeChartBarSpan,
  getOfficeChartRangeText,
  getOfficeChartSeatText,
  OfficeChartLabelAlign,
  separateOfficeChartBarSpans,
} from '@/lib/officeChart'
import { cn } from '@/lib/utils'
import type { PartyNote } from '@/types/people/interfaces'
import { Link } from '@tanstack/react-router'
import type { CSSProperties, MouseEvent } from 'react'
import { Fragment, useLayoutEffect, useMemo, useRef, useState } from 'react'

const GRID_CLASS_NAME =
  'grid grid-cols-[11rem_12.5rem_minmax(0,1fr)] @max-[480px]:grid-cols-[12rem_minmax(0,1fr)]'
const TRACK_CLASS_NAME = 'relative col-3 @max-[480px]:col-2'
const AXIS_LABEL_CLASS_NAME = 'absolute top-0.5 whitespace-nowrap'
const LANE_CLASS_NAME = cn(GRID_CLASS_NAME, 'border-separator border-t py-0.5')
const LANE_NAME_CLASS_NAME =
  'col-1 row-[1/span_var(--row-count)] pr-2 text-sm leading-5 font-semibold @max-[480px]:col-span-full @max-[480px]:row-auto'
const LANE_ROW_LABEL_CLASS_NAME =
  'col-2 pr-2 text-[13px] leading-5 @max-[480px]:col-1 @max-[480px]:pr-1.5 @max-[480px]:text-xs'
const ROW_LABEL_CLASS_NAME =
  'col-[1/3] pr-2 text-sm leading-5 @max-[480px]:col-1'
const COUNT_ROW_CLASS_NAME = cn(GRID_CLASS_NAME, 'py-0.5')

interface CountRow {
  label: string
  definition?: string
  getCount: (count: ParliamentCountData, billCount: number) => number
}

const SPEAKING_COUNT_ROWS: CountRow[] = [
  { label: 'Paragraphs', getCount: (count) => count.speech_count },
  {
    label: 'Questions asked',
    definition: QUESTION_DEFINITION,
    getCount: (count) => count.questions_asked_count,
  },
  {
    label: 'Bills',
    definition: BILL_DEFINITION,
    getCount: (_, billCount) => billCount,
  },
]

const ATTENDANCE_COUNT_ROWS: CountRow[] = [
  { label: 'Present', getCount: (count) => count.present_count },
  {
    label: 'Absent',
    definition: ABSENCE_DEFINITION,
    getCount: (count) => count.absent_count,
  },
]

const COUNT_ROW_GROUPS = [SPEAKING_COUNT_ROWS, ATTENDANCE_COUNT_ROWS]

interface ChartPersonRecordProps {
  memberships: PersonMembershipData[]
  parliamentCounts: ParliamentCountData[]
  membershipToPartyNote: Map<PersonMembershipData, PartyNote>
  officeMemberships: PersonPrintedRangesMembershipData[]
  parliamentToBillCount: Map<number, number>
  parliaments: ParliamentData[]
}

interface ChartRecordBarProps {
  style: CSSProperties
  label: string
  title: string
  lines: string[]
  note: string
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

function getColumnSpanStyle(
  span: OfficeChartColumnSpan,
  columnCount: number
): CSSProperties {
  return {
    left: `${(span.firstIndex / columnCount) * 100}%`,
    width: `${((span.lastIndex - span.firstIndex + 1) / columnCount) * 100}%`,
  }
}

function renderHeading(id: string, name: string, isFirst: boolean) {
  return (
    <div className={cn('sticky left-0 w-fit pb-2', !isFirst && 'pt-6')}>
      <HeadingSection
        id={id}
        name={name}
        headingClassName="font-serif text-xl lg:text-2xl"
      />
    </div>
  )
}

function renderNoneRow() {
  return (
    <div className={LANE_CLASS_NAME}>
      <div className={cn(ROW_LABEL_CLASS_NAME, 'text-muted-foreground')}>
        None
      </div>
    </div>
  )
}

function renderConstituencies(constituencies: string[]) {
  return constituencies.map((constituency, index) => (
    <Fragment key={constituency}>
      {index > 0 && ', '}
      {isConstituency(constituency) ? (
        <Link
          to="/search"
          search={{ constituency }}
          className="text-link focus-visible:decoration-ring outline-hidden hover:underline focus-visible:underline"
        >
          {constituency}
        </Link>
      ) : (
        constituency
      )}
    </Fragment>
  ))
}

function renderCountLabel(countRow: CountRow) {
  if (countRow.definition === undefined) return countRow.label
  return (
    <TooltipDefinition definition={countRow.definition}>
      <span className={DEFINED_TERM_CLASS_NAME}>{countRow.label}</span>
    </TooltipDefinition>
  )
}

function ChartRecordBar({
  style,
  label,
  title,
  lines,
  note,
}: ChartRecordBarProps) {
  const [isOpen, setIsOpen] = useState<boolean>(false)
  const shownLines = lines.filter((line) => line !== '')

  function openOnClick(event: MouseEvent<HTMLButtonElement>) {
    event.preventDefault()
    setIsOpen(true)
  }

  return (
    <Tooltip open={isOpen} onOpenChange={setIsOpen}>
      <TooltipTrigger asChild>
        <button
          type="button"
          aria-label={label}
          style={style}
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
        aria-label={`${shownLines.join(', ')}${note === '' ? '' : `. ${note}`}`}
        className="max-w-72 text-left"
      >
        <p className="font-medium">{title}</p>
        {shownLines.map((line) => (
          <p key={line}>{line}</p>
        ))}
        {note !== '' && <p className="mt-2">{note}</p>}
      </TooltipContent>
    </Tooltip>
  )
}

export function ChartPersonRecord({
  memberships,
  parliamentCounts,
  membershipToPartyNote,
  officeMemberships,
  parliamentToBillCount,
  parliaments,
}: ChartPersonRecordProps) {
  const officeLanes = useMemo(
    () => buildOfficeChartLanes(officeMemberships),
    [officeMemberships]
  )
  const columns = useMemo(
    () =>
      buildOfficeChartColumns(
        officeMemberships,
        [
          ...memberships.map((membership) => membership.parliament_number),
          ...parliamentCounts.map((count) => count.parliament_number),
          ...parliamentToBillCount.keys(),
        ],
        parliaments
      ),
    [
      officeMemberships,
      memberships,
      parliamentCounts,
      parliamentToBillCount,
      parliaments,
    ]
  )
  const partyLanes = useMemo(
    () =>
      buildOfficeChartPartyLanes(memberships, columns, membershipToPartyNote),
    [memberships, columns, membershipToPartyNote]
  )
  const headerTrackRef = useRef<HTMLDivElement>(null)
  const [parliamentFits, setParliamentFits] = useState<
    OfficeChartLabelFit[] | undefined
  >(undefined)
  const [trackWidth, setTrackWidth] = useState<number>(0)

  useLayoutEffect(
    function fitAxisLabels() {
      const headerTrack = headerTrackRef.current
      if (!headerTrack) return
      const parliamentLabels = columns.map((column) =>
        formatOfficeChartParliament(column.parliamentNumber)
      )

      function fitLabels() {
        if (!headerTrack) return
        setTrackWidth(headerTrack.clientWidth)
        const measureParliament = getTextMeasurer(headerTrack)
        setParliamentFits(
          fitOfficeChartLabels(
            parliamentLabels.map(measureParliament),
            headerTrack.clientWidth
          )
        )
      }

      fitLabels()
      void document.fonts.ready.then(fitLabels)
      const resizeObserver = new ResizeObserver(fitLabels)
      resizeObserver.observe(headerTrack)
      return () => resizeObserver.disconnect()
    },
    [columns]
  )

  function formatCount(countRow: CountRow, parliamentNumber: number) {
    const count = parliamentCounts.find(
      (parliamentCount) =>
        parliamentCount.parliament_number === parliamentNumber
    )
    if (count === undefined) return null
    return countRow
      .getCount(count, parliamentToBillCount.get(parliamentNumber) ?? 0)
      .toLocaleString(NUMBER_LOCALE)
  }

  function renderColumnShades() {
    return (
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
    )
  }

  function renderAxis() {
    return (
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
            const fit = parliamentFits?.[index]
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
    )
  }

  function renderPartyLanes() {
    if (partyLanes.length === 0) return renderNoneRow()
    return partyLanes.map((lane) => (
      <div
        key={`${lane.party}-${lane.isMember}`}
        className={LANE_CLASS_NAME}
        style={{ '--row-count': lane.seatRows.length } as CSSProperties}
      >
        <div
          className={cn(
            LANE_NAME_CLASS_NAME,
            !lane.seatRows.some((row) => row.isPrinted) && 'col-[1/3]'
          )}
        >
          {lane.party}
          {!lane.isMember && ' (not a member)'}
          {lane.notes.map((note) => (
            <TextPartyNoteMarker key={note.number} partyNote={note} />
          ))}
        </div>
        {lane.seatRows.map((row) => (
          <Fragment key={row.constituencies.join()}>
            {row.isPrinted && (
              <div className={LANE_ROW_LABEL_CLASS_NAME}>
                {renderConstituencies(row.constituencies)}
              </div>
            )}
            <div className={cn(TRACK_CLASS_NAME, 'h-5 self-start')}>
              {row.spans.map((span) => {
                const { label, title, seat, period, parliaments, sittings } =
                  getOfficeChartSeatText(lane, row, span)
                return (
                  <ChartRecordBar
                    key={span.firstIndex}
                    style={getColumnSpanStyle(span, columns.length)}
                    label={label}
                    title={title}
                    lines={[seat, period, parliaments, sittings]}
                    note=""
                  />
                )
              })}
            </div>
          </Fragment>
        ))}
      </div>
    ))
  }

  function renderOfficeLanes() {
    if (officeLanes.length === 0) return renderNoneRow()
    return officeLanes.map((lane, laneIndex) => (
      <div
        key={lane.name}
        className={LANE_CLASS_NAME}
        style={{ '--row-count': lane.rows.length } as CSSProperties}
      >
        <div
          className={cn(
            LANE_NAME_CLASS_NAME,
            lane.rows.every((row) => row.role === '') && 'col-[1/3]'
          )}
        >
          {lane.name}
        </div>
        {lane.rows.map((row, rowIndex) => (
          <Fragment key={row.role}>
            {row.role !== '' && (
              <div
                className={cn(
                  LANE_ROW_LABEL_CLASS_NAME,
                  'text-muted-foreground'
                )}
              >
                {row.role}
              </div>
            )}
            <div className={cn(TRACK_CLASS_NAME, 'min-h-5')}>
              {separateOfficeChartBarSpans(
                row.ranges.map((chartRange) =>
                  getOfficeChartBarSpan(columns, chartRange.range)
                ),
                trackWidth
              ).map((span, rangeIndex) => {
                const { title, period, parliament, sittings, note } =
                  getOfficeChartRangeText(row.ranges[rangeIndex])
                return (
                  <ChartRecordBar
                    key={`${laneIndex}-${rowIndex}-${rangeIndex}`}
                    style={{ left: `${span.left}%`, width: `${span.width}%` }}
                    label={title}
                    title={title}
                    lines={[period, parliament, sittings]}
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

  function renderActivity() {
    if (parliamentCounts.length === 0) return renderNoneRow()
    return (
      <div className="border-separator border-t pt-1">
        {COUNT_ROW_GROUPS.map((group, groupIndex) => (
          <div key={group[0].label} className={cn(groupIndex > 0 && 'mt-3')}>
            {group.map((countRow) => (
              <div key={countRow.label} className={COUNT_ROW_CLASS_NAME}>
                <div className={ROW_LABEL_CLASS_NAME}>
                  {renderCountLabel(countRow)}
                </div>
                <div
                  className={cn(
                    TRACK_CLASS_NAME,
                    'grid grid-cols-[repeat(var(--column-count),minmax(0,1fr))]'
                  )}
                >
                  {columns.map((column) => (
                    <span
                      key={column.parliamentNumber}
                      className="text-center text-sm leading-5 tabular-nums @max-[480px]:text-[13px]"
                    >
                      {formatCount(countRow, column.parliamentNumber)}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        ))}
      </div>
    )
  }

  return (
    <div className="@container overflow-x-auto">
      <div
        className="max-w-[calc(23.5rem+var(--column-count)*5rem)] min-w-[min(55rem,calc(23.5rem+var(--column-count)*5rem))] @max-[480px]:max-w-[calc(12rem+var(--column-count)*5rem)] @max-[480px]:min-w-[calc(12rem+var(--column-count)*3.5rem)]"
        style={{ '--column-count': columns.length } as CSSProperties}
      >
        {renderHeading(
          'party-and-constituency',
          'Party and constituency',
          true
        )}
        <div className="relative isolate">
          {renderColumnShades()}
          {renderAxis()}
          {renderPartyLanes()}
          {renderHeading('offices', 'Offices', false)}
          {renderOfficeLanes()}
          {renderHeading('activity', 'Activity', false)}
          {renderActivity()}
        </div>
      </div>
    </div>
  )
}
