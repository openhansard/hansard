import type {
  LegislativeAssemblyData,
  ParliamentData,
} from '@/api/parliaments/getAllParliaments'
import type {
  ParliamentCountData,
  PersonMembershipData,
} from '@/api/people/getPerson'
import type { PersonPrintedRangesMembershipData } from '@/api/people/getPersonPrintedRanges'
import { ChartAssemblyHeading } from '@/components/layout/ChartAssemblyHeading'
import { ChartColumnShades } from '@/components/layout/ChartColumnShades'
import { ChartParliamentAxis } from '@/components/layout/ChartParliamentAxis'
import { ChartPinnedBackdrop } from '@/components/layout/ChartPinnedBackdrop'
import { ChartRecordBar } from '@/components/layout/ChartRecordBar'
import { HeadingSection } from '@/components/layout/HeadingSection'
import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import { SkeletonChartLane } from '@/components/layout/SkeletonChart'
import { TextAssemblyNoteMarker } from '@/components/people/TextAssemblyNoteMarker'
import { TextPartyNoteMarker } from '@/components/people/TextPartyNoteMarker'
import { TextSeatNoteMarker } from '@/components/people/TextSeatNoteMarker'
import { Skeleton } from '@/components/ui/skeleton'
import {
  ABSENCE_DEFINITION,
  CHART_FRAME_CLASS_NAME,
  CHART_GRID_CLASS_NAME,
  CHART_LANE_CLASS_NAME,
  CHART_LANE_NAME_CLASS_NAME,
  CHART_LANE_ROW_LABEL_CLASS_NAME,
  CHART_PINNED_CLASS_NAME,
  CHART_PINNED_CONTROLS_CLASS_NAME,
  CHART_PINNED_SCROLL_CLASS_NAME,
  CHART_SCROLLER_CLASS_NAME,
  CHART_TRACK_CLASS_NAME,
  LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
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
import { useOpenChartAtNewest } from '@/hooks/useOpenChartAtNewest'
import { getAssemblyNoteRefLetters, getSeatRowKey } from '@/lib/assemblyNote'
import { isConstituency } from '@/lib/constituency'
import { formatLegislativeAssembly } from '@/lib/format'
import { findLegislativeAssembly } from '@/lib/legislativeAssemblies'
import type { OfficeChartColumn, OfficeChartSeatRow } from '@/lib/officeChart'
import {
  buildOfficeChartBars,
  buildOfficeChartColumns,
  buildOfficeChartLanes,
  buildOfficeChartPartyLanes,
  formatOfficeChartParliament,
  getOfficeChartColumnKey,
  getOfficeChartMergedText,
  getOfficeChartRangeText,
  getOfficeChartSeatBarSpans,
  getOfficeChartSeatText,
} from '@/lib/officeChart'
import { cn, getNewestMembershipNote } from '@/lib/utils'
import type {
  AssemblyNote,
  NumberedSeatNote,
  PartyNote,
} from '@/types/people/interfaces'
import { Link } from '@tanstack/react-router'
import type { CSSProperties } from 'react'
import { Fragment, useMemo } from 'react'

const ROW_LABEL_CLASS_NAME = cn(
  'col-[1/3] pr-2 text-sm leading-5 @max-[480px]:col-1',
  CHART_PINNED_CLASS_NAME,
  CHART_PINNED_CONTROLS_CLASS_NAME
)
const COUNT_ROW_CLASS_NAME = cn(CHART_GRID_CLASS_NAME, 'py-0.5')
const FIRST_NUMBERED_PARLIAMENT = LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER + 1
const HEADING_CLASS_NAME = cn(
  'font-serif text-xl lg:text-2xl',
  CHART_PINNED_SCROLL_CLASS_NAME
)
// One column while the person loads: 263 of 574 people sat in one Parliament
const LOADING_COLUMNS: OfficeChartColumn[] = [
  {
    parliamentNumber: 0,
    legislativeAssemblyElectionYear: null,
    firstDay: 0,
    lastDay: 0,
  },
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
  membershipToSeatNote?: Map<PersonMembershipData, NumberedSeatNote>
  assemblyNotes?: AssemblyNote[]
  officeMemberships?: PersonPrintedRangesMembershipData[]
  columnKeyToBillCount?: Map<string, number>
  parliaments?: ParliamentData[]
  legislativeAssemblies?: LegislativeAssemblyData[]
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

// On a phone, covers the bars that scroll left of a row with no label.
function renderPinnedBlank() {
  return (
    <div
      className={cn(
        CHART_LANE_ROW_LABEL_CLASS_NAME,
        'hidden @max-[480px]:block'
      )}
    />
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

function renderCountBar(columnKey: string) {
  return (
    <span key={columnKey} className="flex justify-center">
      <Skeleton className="my-0.5 h-4 w-6" />
    </span>
  )
}

interface RecordColumn {
  parliamentNumber: number
  legislativeAssemblyElectionYear: number | null
}

function buildLoadingColumns(
  recordColumns: RecordColumn[]
): OfficeChartColumn[] {
  const assemblyElectionYears = [
    ...new Set(
      recordColumns
        .filter(
          (column) =>
            column.parliamentNumber === LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
        )
        .map((column) => column.legislativeAssemblyElectionYear)
    ),
  ].sort((first, second) => (first ?? 0) - (second ?? 0))
  const parliamentNumbers = recordColumns
    .map((column) => column.parliamentNumber)
    .filter(
      (parliamentNumber) =>
        parliamentNumber !== LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
    )
  const lowest =
    assemblyElectionYears.length === 0
      ? Math.min(...parliamentNumbers)
      : FIRST_NUMBERED_PARLIAMENT
  const highest = Math.max(...parliamentNumbers)
  return [
    ...assemblyElectionYears.map((legislativeAssemblyElectionYear) => ({
      parliamentNumber: LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
      legislativeAssemblyElectionYear,
      firstDay: 0,
      lastDay: 0,
    })),
    ...Array.from(
      { length: Math.max(highest - lowest + 1, 0) },
      (_, index) => ({
        parliamentNumber: lowest + index,
        legislativeAssemblyElectionYear: null,
        firstDay: 0,
        lastDay: 0,
      })
    ),
  ]
}

export function ChartPersonRecord({
  personId,
  memberships,
  parliamentCounts,
  membershipToPartyNote,
  membershipToSeatNote,
  assemblyNotes = [],
  officeMemberships,
  columnKeyToBillCount,
  parliaments,
  legislativeAssemblies,
}: ChartPersonRecordProps) {
  const isPersonLoading =
    memberships === undefined ||
    parliamentCounts === undefined ||
    membershipToPartyNote === undefined ||
    membershipToSeatNote === undefined
  const areOfficesLoading =
    officeMemberships === undefined || parliaments === undefined
  // the loading columns have no days to place a seat note's date on
  const areColumnsDated =
    parliaments !== undefined && legislativeAssemblies !== undefined
  const summaryPartyNote =
    memberships && membershipToPartyNote
      ? getNewestMembershipNote(memberships, membershipToPartyNote)
      : undefined
  const summarySeatNote =
    memberships && membershipToSeatNote
      ? getNewestMembershipNote(memberships, membershipToSeatNote)
      : undefined
  const officeLanes = useMemo(
    () => buildOfficeChartLanes(officeMemberships ?? []),
    [officeMemberships]
  )
  const columns = useMemo(() => {
    if (memberships === undefined || parliamentCounts === undefined) {
      return LOADING_COLUMNS
    }
    const recordColumns: RecordColumn[] = [
      ...memberships.map((membership) => ({
        parliamentNumber: membership.parliament_number,
        legislativeAssemblyElectionYear:
          membership.legislative_assembly_election_year,
      })),
      ...parliamentCounts.map((count) => ({
        parliamentNumber: count.parliament_number,
        legislativeAssemblyElectionYear:
          count.legislative_assembly_election_year,
      })),
    ]
    const recordColumnKeys = [
      ...recordColumns.map((column) =>
        getOfficeChartColumnKey(
          column.parliamentNumber,
          column.legislativeAssemblyElectionYear
        )
      ),
      ...(columnKeyToBillCount?.keys() ?? []),
    ]
    if (parliaments === undefined || legislativeAssemblies === undefined)
      return buildLoadingColumns(recordColumns)
    return buildOfficeChartColumns(
      officeMemberships ?? [],
      recordColumnKeys,
      parliaments,
      legislativeAssemblies
    )
  }, [
    officeMemberships,
    memberships,
    parliamentCounts,
    columnKeyToBillCount,
    parliaments,
    legislativeAssemblies,
  ])
  const partyLanes = useMemo(
    () =>
      memberships && membershipToPartyNote
        ? buildOfficeChartPartyLanes(
            memberships,
            columns,
            membershipToPartyNote,
            areColumnsDated ? membershipToSeatNote : undefined
          )
        : [],
    [
      memberships,
      columns,
      membershipToPartyNote,
      membershipToSeatNote,
      areColumnsDated,
    ]
  )
  const parliamentLabels = useMemo(
    () =>
      isPersonLoading
        ? []
        : columns.map((column) =>
            formatOfficeChartParliament(
              column.parliamentNumber,
              column.legislativeAssemblyElectionYear
            )
          ),
    [isPersonLoading, columns]
  )
  const parliamentAccessibleLabels = useMemo(
    () =>
      parliamentLabels.map((label, index) => {
        const electionYear = columns[index]?.legislativeAssemblyElectionYear
        if (electionYear === null || electionYear === undefined) return label
        const legislativeAssembly = findLegislativeAssembly(
          legislativeAssemblies ?? [],
          electionYear
        )
        return legislativeAssembly === undefined
          ? label
          : formatLegislativeAssembly(legislativeAssembly)
      }),
    [parliamentLabels, columns, legislativeAssemblies]
  )
  const { trackRef, fits, trackWidth } = useFitChartAxisLabels(parliamentLabels)
  const { scrollerRef } = useOpenChartAtNewest(columns.length)

  function renderCount(countRow: CountRow, column: OfficeChartColumn) {
    const columnKey = getOfficeChartColumnKey(
      column.parliamentNumber,
      column.legislativeAssemblyElectionYear
    )
    if (parliamentCounts === undefined) return renderCountBar(columnKey)
    const count = parliamentCounts.find(
      (parliamentCount) =>
        getOfficeChartColumnKey(
          parliamentCount.parliament_number,
          parliamentCount.legislative_assembly_election_year
        ) === columnKey
    )
    const cellClassName =
      'text-center text-sm leading-5 tabular-nums @max-[480px]:text-[13px]'
    if (count === undefined) {
      return <span key={columnKey} className={cellClassName} />
    }
    if (countRow === BILL_COUNT_ROW && columnKeyToBillCount === undefined) {
      return renderCountBar(columnKey)
    }
    return (
      <span key={columnKey} className={cellClassName}>
        {countRow
          .getCount(count, columnKeyToBillCount?.get(columnKey) ?? 0)
          .toLocaleString(NUMBER_LOCALE)}
      </span>
    )
  }

  function renderAssemblyNoteMarkers(rowKey: string) {
    return assemblyNotes.map((assemblyNote) => {
      const rowIndex = assemblyNote.rowKeys.indexOf(rowKey)
      if (rowIndex === -1) return null
      return (
        <TextAssemblyNoteMarker
          key={assemblyNote.id}
          noteId={assemblyNote.id}
          number={assemblyNote.number}
          refLetter={getAssemblyNoteRefLetters(assemblyNote)[rowIndex]}
        />
      )
    })
  }

  function renderSeatNoteMarkers(row: OfficeChartSeatRow) {
    return row.spans
      .flatMap((span) => span.memberships)
      .flatMap((membership) => membershipToSeatNote?.get(membership) ?? [])
      .map((seatNote) => (
        <TextSeatNoteMarker
          key={seatNote.number}
          seatNote={seatNote}
          refLetter={
            seatNote.number === summarySeatNote?.number
              ? RECORD_NOTE_REF_LETTER
              : undefined
          }
        />
      ))
  }

  function renderPartyLanes() {
    if (isPersonLoading) return <SkeletonChartLane />
    if (partyLanes.length === 0) return renderNoneRow()
    return partyLanes.map((lane) => (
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
          {lane.seatRows
            .filter((row) => !row.isPrinted)
            .flatMap(renderSeatNoteMarkers)}
        </div>
        {lane.seatRows.map((row) => (
          <Fragment key={row.constituencies.join()}>
            {!row.isPrinted && renderPinnedBlank()}
            {row.isPrinted && (
              <div className={CHART_LANE_ROW_LABEL_CLASS_NAME}>
                {renderConstituencies(row.constituencies)}
                {renderSeatNoteMarkers(row)}
                {renderAssemblyNoteMarkers(
                  getSeatRowKey(lane.party, lane.isMember, row.constituencies)
                )}
              </div>
            )}
            <div className={cn(CHART_TRACK_CLASS_NAME, 'h-5 self-start')}>
              {row.spans.map((span) => {
                const {
                  barLabels,
                  title,
                  seat,
                  periods,
                  parliaments,
                  sittings,
                } = getOfficeChartSeatText(
                  lane,
                  row,
                  span,
                  legislativeAssemblies ?? []
                )
                return getOfficeChartSeatBarSpans(
                  columns,
                  span,
                  trackWidth
                ).map(({ left, width }, barIndex) => (
                  <ChartRecordBar
                    key={`${span.firstIndex}-${barIndex}`}
                    style={{ left: `${left}%`, width: `${width}%` }}
                    label={barLabels[barIndex]}
                    title={title}
                    lines={[seat, ...periods, parliaments, sittings]}
                    note=""
                  />
                ))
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
            {row.role === '' && renderPinnedBlank()}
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
                        label={`${title}, ${period}`}
                        title={title}
                        lines={[period, parliament, sittings]}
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
                      title={row.role === '' ? lane.name : row.role}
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
                  {columns.map((column) => renderCount(countRow, column))}
                </div>
              </div>
            ))}
          </div>
        ))}
      </div>
    )
  }

  return (
    <div ref={scrollerRef} className={CHART_SCROLLER_CLASS_NAME}>
      <div
        className={CHART_FRAME_CLASS_NAME}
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
          <ChartPinnedBackdrop />
          <ChartAssemblyHeading columns={columns} />
          <ChartParliamentAxis
            labels={parliamentLabels}
            accessibleLabels={parliamentAccessibleLabels}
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
