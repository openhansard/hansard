import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import type {
  ParliamentCountData,
  PersonMembershipData,
} from '@/api/people/getPerson'
import type { PersonPrintedRangesMembershipData } from '@/api/people/getPersonPrintedRanges'
import { ChartColumnShades } from '@/components/layout/ChartColumnShades'
import { ChartParliamentAxis } from '@/components/layout/ChartParliamentAxis'
import { ChartRecordBar } from '@/components/layout/ChartRecordBar'
import { HeadingSection } from '@/components/layout/HeadingSection'
import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import { SkeletonChartLane } from '@/components/layout/SkeletonChart'
import { TextPartyNoteMarker } from '@/components/people/TextPartyNoteMarker'
import { TextSeatNoteMarker } from '@/components/people/TextSeatNoteMarker'
import { Skeleton } from '@/components/ui/skeleton'
import {
  ABSENCE_DEFINITION,
  CHART_GRID_CLASS_NAME,
  CHART_LANE_CLASS_NAME,
  CHART_LANE_NAME_CLASS_NAME,
  CHART_LANE_ROW_LABEL_CLASS_NAME,
  CHART_TRACK_CLASS_NAME,
  LINK_CLASS_NAME,
  NUMBER_LOCALE,
  QUESTION_DEFINITION,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import {
  BILL_DEFINITION,
  RECORD_NOTE_REF_LETTER,
} from '@/constants/people/constants'
import { useFitChartAxisLabels } from '@/hooks/useFitChartAxisLabels'
import { isConstituency } from '@/lib/constituency'
import type {
  OfficeChartColumn,
  OfficeChartColumnSpan,
} from '@/lib/officeChart'
import {
  buildOfficeChartBars,
  buildOfficeChartColumns,
  buildOfficeChartLanes,
  buildOfficeChartPartyLanes,
  formatOfficeChartAssemblyGapNote,
  formatOfficeChartParliament,
  getOfficeChartMergedText,
  getOfficeChartRangeText,
  getOfficeChartSeatText,
} from '@/lib/officeChart'
import { cn, getNewestMembershipPartyNote } from '@/lib/utils'
import type { PartyNote, SeatNote } from '@/types/people/interfaces'
import { Link } from '@tanstack/react-router'
import type { CSSProperties } from 'react'
import { Fragment, useMemo } from 'react'

const ROW_LABEL_CLASS_NAME =
  'col-[1/3] pr-2 text-sm leading-5 @max-[480px]:col-1'
const COUNT_ROW_CLASS_NAME = cn(CHART_GRID_CLASS_NAME, 'py-0.5')
const ASSEMBLY_GAP_DASH = '\u2014'
const HEADING_CLASS_NAME = 'font-serif text-xl lg:text-2xl'
// One column while the person loads: 263 of 574 people sat in one Parliament
const LOADING_COLUMNS: OfficeChartColumn[] = [
  { parliamentNumber: 0, firstDay: 0, lastDay: 0 },
]

interface CountRow {
  label: string
  definition?: string
  getCount: (count: ParliamentCountData, billCount: number) => number
}

const BILL_COUNT_ROW: CountRow = {
  label: 'Bills',
  definition: BILL_DEFINITION,
  getCount: (_, billCount) => billCount,
}

const SPEAKING_COUNT_ROWS: CountRow[] = [
  { label: 'Paragraphs', getCount: (count) => count.speech_count },
  {
    label: 'Questions asked',
    definition: QUESTION_DEFINITION,
    getCount: (count) => count.questions_asked_count,
  },
  BILL_COUNT_ROW,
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

// Each record prop is undefined while its query loads, and the chart draws a
// bar where that data will land. Memberships and counts come with the person.
interface ChartPersonRecordProps {
  personId: number
  memberships?: PersonMembershipData[]
  parliamentCounts?: ParliamentCountData[]
  membershipToPartyNote?: Map<PersonMembershipData, PartyNote>
  seatNote?: SeatNote
  seatNoteNumber?: number
  officeMemberships?: PersonPrintedRangesMembershipData[]
  parliamentToBillCount?: Map<number, number>
  parliaments?: ParliamentData[]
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

function renderHeading(
  id: string,
  name: string,
  isFirst: boolean,
  isPersonLoading: boolean
) {
  return (
    <div className={cn('sticky left-0 w-fit pb-2', !isFirst && 'pt-6')}>
      {isPersonLoading ? (
        // no id while the person loads: the loaded page mounts its own heading,
        // and a linked #activity should scroll once, to that one
        <div className="flex items-center gap-2">
          <h2 className={cn('min-w-0', HEADING_CLASS_NAME)}>{name}</h2>
        </div>
      ) : (
        <HeadingSection
          id={id}
          name={name}
          headingClassName={HEADING_CLASS_NAME}
        >
          {name}
        </HeadingSection>
      )}
    </div>
  )
}

function renderNoneRow() {
  return (
    <div className={CHART_LANE_CLASS_NAME}>
      <div className={cn(ROW_LABEL_CLASS_NAME, 'text-muted-foreground')}>
        None
      </div>
    </div>
  )
}

function renderAssemblyGapDash(note: string, columnCount: number) {
  return (
    <span
      className="absolute inset-y-0 flex items-center justify-center text-sm leading-5"
      style={getColumnSpanStyle({ firstIndex: 0, lastIndex: 0 }, columnCount)}
    >
      <PopoverDefinition definition={note}>
        <span className="text-muted-foreground px-2 py-0.5">
          <span className={DEFINED_TERM_CLASS_NAME}>{ASSEMBLY_GAP_DASH}</span>
        </span>
      </PopoverDefinition>
    </span>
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
          className={LINK_CLASS_NAME}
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
    <PopoverDefinition definition={countRow.definition}>
      <span className={DEFINED_TERM_CLASS_NAME}>{countRow.label}</span>
    </PopoverDefinition>
  )
}

function renderCountBar(parliamentNumber: number) {
  return (
    <span key={parliamentNumber} className="flex justify-center">
      <Skeleton className="my-0.5 h-4 w-6" />
    </span>
  )
}

function buildLoadingColumns(parliamentNumbers: number[]): OfficeChartColumn[] {
  const lowest = Math.min(...parliamentNumbers)
  const highest = Math.max(...parliamentNumbers)
  return Array.from({ length: highest - lowest + 1 }, (_, index) => ({
    parliamentNumber: lowest + index,
    firstDay: 0,
    lastDay: 0,
  }))
}

export function ChartPersonRecord({
  personId,
  memberships,
  parliamentCounts,
  membershipToPartyNote,
  seatNote,
  seatNoteNumber,
  officeMemberships,
  parliamentToBillCount,
  parliaments,
}: ChartPersonRecordProps) {
  const isPersonLoading =
    memberships === undefined ||
    parliamentCounts === undefined ||
    membershipToPartyNote === undefined
  const areOfficesLoading =
    officeMemberships === undefined || parliaments === undefined
  const summaryPartyNote =
    memberships && membershipToPartyNote
      ? getNewestMembershipPartyNote(memberships, membershipToPartyNote)
      : undefined
  const officeLanes = useMemo(
    () => buildOfficeChartLanes(officeMemberships ?? []),
    [officeMemberships]
  )
  const columns = useMemo(() => {
    if (memberships === undefined || parliamentCounts === undefined) {
      return LOADING_COLUMNS
    }
    const parliamentNumbers = [
      ...memberships.map((membership) => membership.parliament_number),
      ...parliamentCounts.map((count) => count.parliament_number),
      ...(parliamentToBillCount?.keys() ?? []),
    ]
    if (parliaments === undefined) return buildLoadingColumns(parliamentNumbers)
    return buildOfficeChartColumns(
      officeMemberships ?? [],
      parliamentNumbers,
      parliaments
    )
  }, [
    officeMemberships,
    memberships,
    parliamentCounts,
    parliamentToBillCount,
    parliaments,
  ])
  const partyLanes = useMemo(
    () =>
      memberships && membershipToPartyNote
        ? buildOfficeChartPartyLanes(
            memberships,
            columns,
            membershipToPartyNote
          )
        : [],
    [memberships, columns, membershipToPartyNote]
  )
  const assemblyGapNote = useMemo(
    () =>
      parliaments === undefined
        ? ''
        : formatOfficeChartAssemblyGapNote(columns, partyLanes),
    [parliaments, columns, partyLanes]
  )
  const parliamentLabels = useMemo(
    () =>
      isPersonLoading
        ? []
        : columns.map((column) =>
            formatOfficeChartParliament(column.parliamentNumber)
          ),
    [isPersonLoading, columns]
  )
  const { trackRef, fits, trackWidth } = useFitChartAxisLabels(parliamentLabels)

  function renderCount(countRow: CountRow, parliamentNumber: number) {
    if (parliamentCounts === undefined) return renderCountBar(parliamentNumber)
    const count = parliamentCounts.find(
      (parliamentCount) =>
        parliamentCount.parliament_number === parliamentNumber
    )
    const cellClassName =
      'text-center text-sm leading-5 tabular-nums @max-[480px]:text-[13px]'
    if (count === undefined) {
      return <span key={parliamentNumber} className={cellClassName} />
    }
    if (countRow === BILL_COUNT_ROW && parliamentToBillCount === undefined) {
      return renderCountBar(parliamentNumber)
    }
    return (
      <span key={parliamentNumber} className={cellClassName}>
        {countRow
          .getCount(count, parliamentToBillCount?.get(parliamentNumber) ?? 0)
          .toLocaleString(NUMBER_LOCALE)}
      </span>
    )
  }

  function renderPartyLanes() {
    if (isPersonLoading) return <SkeletonChartLane />
    if (partyLanes.length === 0) return renderNoneRow()
    return partyLanes.map((lane, laneIndex) => (
      <div
        key={`${lane.party}-${lane.isMember}`}
        className={CHART_LANE_CLASS_NAME}
        style={{ '--row-count': lane.seatRows.length } as CSSProperties}
      >
        <div
          className={cn(
            CHART_LANE_NAME_CLASS_NAME,
            !lane.seatRows.some((row) => row.isPrinted) && 'col-[1/3]'
          )}
        >
          {lane.party}
          {!lane.isMember && ' (not a member)'}
          {lane.notes.map((note) => (
            <TextPartyNoteMarker
              key={note.number}
              partyNote={note}
              refLetter={
                note.number === summaryPartyNote?.number
                  ? RECORD_NOTE_REF_LETTER
                  : undefined
              }
            />
          ))}
        </div>
        {lane.seatRows.map((row, rowIndex) => (
          <Fragment key={row.constituencies.join()}>
            {row.isPrinted && (
              <div className={CHART_LANE_ROW_LABEL_CLASS_NAME}>
                {renderConstituencies(row.constituencies)}
                {seatNote !== undefined &&
                  seatNoteNumber !== undefined &&
                  row.spans.some((span) =>
                    span.memberships.some(
                      (membership) =>
                        membership.parliament_number ===
                        seatNote.parliamentNumber
                    )
                  ) && (
                    <TextSeatNoteMarker
                      number={seatNoteNumber}
                      refLetter={RECORD_NOTE_REF_LETTER}
                    />
                  )}
              </div>
            )}
            <div className={cn(CHART_TRACK_CLASS_NAME, 'h-5 self-start')}>
              {assemblyGapNote !== '' &&
                laneIndex === 0 &&
                rowIndex === 0 &&
                renderAssemblyGapDash(assemblyGapNote, columns.length)}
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
    // On a phone an office takes two lines and None one, and about half of
    // person page views are of members with no printed office
    if (areOfficesLoading) return <SkeletonChartLane hasPhoneTrack={false} />
    if (officeLanes.length === 0) return renderNoneRow()
    return officeLanes.map((lane, laneIndex) => (
      <div
        key={lane.name}
        className={CHART_LANE_CLASS_NAME}
        style={{ '--row-count': lane.rows.length } as CSSProperties}
      >
        <div
          className={cn(
            CHART_LANE_NAME_CLASS_NAME,
            lane.rows.every((row) => row.role === '') && 'col-[1/3]'
          )}
        >
          {lane.slug === null ? (
            lane.name
          ) : (
            <Link
              to="/ministries/$ministrySlug"
              params={{ ministrySlug: lane.slug }}
              search={{ person: personId }}
              className={UNDERLINED_LINK_CLASS_NAME}
            >
              {lane.name}
            </Link>
          )}
        </div>
        {lane.rows.map((row, rowIndex) => (
          <Fragment key={row.role}>
            {row.role !== '' && (
              <div
                className={cn(
                  CHART_LANE_ROW_LABEL_CLASS_NAME,
                  'text-muted-foreground'
                )}
              >
                {row.role}
              </div>
            )}
            <div className={cn(CHART_TRACK_CLASS_NAME, 'min-h-5')}>
              {buildOfficeChartBars(columns, row.ranges, trackWidth).map(
                ({ span, chartRanges }, barIndex) => {
                  const style = {
                    left: `${span.left}%`,
                    width: `${span.width}%`,
                  }
                  const key = `${laneIndex}-${rowIndex}-${barIndex}`
                  if (chartRanges.length === 1) {
                    const { title, period, parliament, sittings, note } =
                      getOfficeChartRangeText(chartRanges[0])
                    return (
                      <ChartRecordBar
                        key={key}
                        style={style}
                        label={title}
                        title={title}
                        lines={[period, parliament, sittings]}
                        note={note}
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
                      title={row.role === '' ? lane.name : row.role}
                      lines={[parliaments]}
                      printings={printings}
                      note={note}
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

  function renderActivity() {
    if (parliamentCounts?.length === 0) return renderNoneRow()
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
                    CHART_TRACK_CLASS_NAME,
                    'grid grid-cols-[repeat(var(--column-count),minmax(0,1fr))]'
                  )}
                >
                  {columns.map((column) =>
                    renderCount(countRow, column.parliamentNumber)
                  )}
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
          true,
          isPersonLoading
        )}
        <div className="relative isolate">
          {!isPersonLoading && (
            <ChartColumnShades
              columns={columns}
              className="left-[23.5rem] @max-[480px]:left-[12rem]"
            />
          )}
          <ChartParliamentAxis
            labels={parliamentLabels}
            trackRef={trackRef}
            fits={fits}
            isLoading={isPersonLoading}
          />
          {renderPartyLanes()}
          {renderHeading('offices', 'Offices', false, isPersonLoading)}
          {renderOfficeLanes()}
          {renderHeading('activity', 'Activity', false, isPersonLoading)}
          {renderActivity()}
        </div>
      </div>
    </div>
  )
}
