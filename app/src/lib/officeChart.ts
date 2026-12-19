import type {
  MinutesTitleData,
  OfficeMisreadData,
  PrintedRangeData,
} from '@/api/offices/getOffices'
import type {
  LegislativeAssemblyData,
  ParliamentData,
} from '@/api/parliaments/getAllParliaments'
import type { PersonMembershipData } from '@/api/people/getPerson'
import type { PersonPrintedRangesMembershipData } from '@/api/people/getPersonPrintedRanges'
import {
  LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
  NUMBER_LOCALE,
  RANGE_SEPARATOR,
} from '@/constants/constants'
import { OfficeMisreadNeighbourSide } from '@/constants/offices/enums'
import {
  NOMINATED_MEMBER_PARTY,
  OFFICE_CHART_ADDRESSES,
  OFFICE_CHART_ADDRESSES_SLOT,
  OFFICE_CHART_ASSEMBLY_LABEL,
  OFFICE_CHART_ATTENDANCE,
  OFFICE_CHART_ATTENDANCE_PRESENT_SLOT,
  OFFICE_CHART_ATTENDANCE_SITTINGS_SLOT,
  OFFICE_CHART_MERGED_LABEL,
  OFFICE_CHART_MERGED_LABEL_DATES_SLOT,
  OFFICE_CHART_MERGED_LABEL_SEPARATOR,
  OFFICE_CHART_MERGED_LABEL_TITLES_SLOT,
  OFFICE_CHART_MERGED_NOTE,
  OFFICE_CHART_MINUTES_NOTE_COUNT_SLOT,
  OFFICE_CHART_MINUTES_NOTE_MINUTES_SLOT,
  OFFICE_CHART_MINUTES_NOTE_NAME,
  OFFICE_CHART_MINUTES_NOTE_ONE,
  OFFICE_CHART_MINUTES_NOTE_OPENING,
  OFFICE_CHART_MINUTES_NOTE_SOME,
  OFFICE_CHART_MINUTES_NOTE_TOTAL_SLOT,
  OFFICE_CHART_MISREAD_NOTE_AFTER,
  OFFICE_CHART_MISREAD_NOTE_BEFORE,
  OFFICE_CHART_MISREAD_NOTE_BOTH_SIDES,
  OFFICE_CHART_MISREAD_NOTE_PRINTED_SLOT,
  OFFICE_CHART_MISREAD_NOTE_READING_SLOT,
  OFFICE_CHART_NOT_A_MEMBER_SUFFIX,
  OFFICE_CHART_NOTE_SEPARATOR,
  OFFICE_CHART_PRINTING_LINE,
  OFFICE_CHART_PRINTING_LINE_DATES_SLOT,
  OFFICE_CHART_PRINTING_LINE_SITTINGS_SLOT,
  OFFICE_CHART_SEAT_SEPARATOR,
} from '@/constants/people/constants'
import { SeatEventKind } from '@/constants/people/enums'
import {
  formatMembershipParliament,
  formatParliament,
  formatParliamentRuns,
  formatSeatEventPeriodDate,
  formatSittingDate,
} from '@/lib/format'
import {
  formatPrintedRangeSittingCount,
  getPrintedRangeSittingDates,
} from '@/lib/memberTimeline'
import type { PartyNote, SeatEvent, SeatNote } from '@/types/people/interfaces'

const DAY_MILLISECONDS = 86_400_000
const LABEL_GAP_PIXELS = 6
const LABEL_LEFT_SLACK_PIXELS = 1
const LABEL_RIGHT_SLACK_PIXELS = 2
const KEY_SEPARATOR = '|'
// NOTE: must match the bar's min-w-2 in ChartPersonRecord
const BAR_MIN_WIDTH_PIXELS = 8
const BAR_GAP_PIXELS = 2
const BAR_TOUCH_TOLERANCE_PIXELS = 0.01
// NOTE: must match the days of the loading columns in ChartPersonRecord
const UNDATED_COLUMN_DAY = 0

export interface OfficeChartRange {
  range: PrintedRangeData
  parliamentNumber: number
  legislativeAssemblyElectionYear: number | null
}

export interface OfficeChartRow {
  role: string
  ranges: OfficeChartRange[]
}

export interface OfficeChartLane {
  name: string
  slug: string | null
  rows: OfficeChartRow[]
}

export interface OfficeChartColumn {
  parliamentNumber: number
  legislativeAssemblyElectionYear: number | null
  firstDay: number
  lastDay: number
}

export interface OfficeChartSeatSpan {
  firstIndex: number
  lastIndex: number
  memberships: PersonMembershipData[]
  seatEvents: SeatEvent[]
}

interface OfficeChartSeatEnds {
  left: number
  right: number
}

interface OfficeChartSeatStretch {
  entered: SeatEvent | null
  vacated: SeatEvent | null
}

export interface OfficeChartSeatRow {
  constituencies: string[]
  isPrinted: boolean
  spans: OfficeChartSeatSpan[]
}

export interface OfficeChartPartyLane {
  party: string
  isMember: boolean
  notes: PartyNote[]
  seatRows: OfficeChartSeatRow[]
}

export interface OfficeChartBarSpan {
  left: number
  width: number
}

export interface OfficeChartBar {
  span: OfficeChartBarSpan
  chartRanges: OfficeChartRange[]
}

export interface OfficeChartRangeText {
  title: string
  period: string
  parliament: string
  sittings: string
  note: string
}

export interface OfficeChartPrinting {
  title: string
  lines: string[]
}

export interface OfficeChartMergedText {
  label: string
  parliaments: string
  printings: OfficeChartPrinting[]
  note: string
}

export interface OfficeChartSeatText {
  barLabels: string[]
  title: string
  seat: string
  periods: string[]
  parliaments: string
  sittings: string
}

export enum OfficeChartLabelAlign {
  CENTRE = 'centre',
  START = 'start',
  END = 'end',
}

export interface OfficeChartLabelFit {
  align: OfficeChartLabelAlign
  isVisible: boolean
}

function getDay(sittingDate: string): number {
  const [year, month, day] = sittingDate.split('-').map(Number)
  return Date.UTC(year, month - 1, day)
}

export function getOfficeChartColumnKey(
  parliamentNumber: number,
  legislativeAssemblyElectionYear: number | null
): string {
  return [parliamentNumber, legislativeAssemblyElectionYear ?? ''].join(
    KEY_SEPARATOR
  )
}

function getOfficeChartColumnCandidates(
  parliaments: ParliamentData[],
  legislativeAssemblies: LegislativeAssemblyData[]
): OfficeChartColumn[] {
  const parliamentColumns = parliaments
    .filter(
      (parliament) =>
        legislativeAssemblies.length === 0 ||
        parliament.parliament_number !== LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
    )
    .map((parliament) => ({
      parliamentNumber: parliament.parliament_number,
      legislativeAssemblyElectionYear: null,
      firstDay: getDay(parliament.first_sitting_date),
      lastDay: getDay(parliament.last_sitting_date),
    }))
  const legislativeAssemblyColumns = legislativeAssemblies.map(
    (legislativeAssembly) => ({
      parliamentNumber: LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
      legislativeAssemblyElectionYear: legislativeAssembly.election_year,
      firstDay: getDay(legislativeAssembly.first_sitting_date),
      lastDay: getDay(legislativeAssembly.last_sitting_date),
    })
  )
  return [...parliamentColumns, ...legislativeAssemblyColumns].sort(
    (first, second) => first.firstDay - second.firstDay
  )
}

export function getOfficeChartRanges(
  memberships: PersonPrintedRangesMembershipData[]
): OfficeChartRange[] {
  return memberships
    .flatMap((membership) =>
      membership.ranges.map((range) => ({
        range,
        parliamentNumber: membership.parliament_number,
        legislativeAssemblyElectionYear:
          membership.legislative_assembly_election_year,
      }))
    )
    .sort((first, second) =>
      first.range.first_print.sitting_date.localeCompare(
        second.range.first_print.sitting_date
      )
    )
}

export function buildOfficeChartLanes(
  memberships: PersonPrintedRangesMembershipData[]
): OfficeChartLane[] {
  const laneToRoleToRanges = new Map<string, Map<string, OfficeChartRange[]>>()
  const laneToSlugs = new Map<string, Set<string | null>>()
  for (const chartRange of getOfficeChartRanges(memberships)) {
    for (const lane of chartRange.range.lanes) {
      const roleToRanges =
        laneToRoleToRanges.get(lane.name) ??
        new Map<string, OfficeChartRange[]>()
      roleToRanges.set(lane.role, [
        ...(roleToRanges.get(lane.role) ?? []),
        chartRange,
      ])
      laneToRoleToRanges.set(lane.name, roleToRanges)
      laneToSlugs.set(
        lane.name,
        (laneToSlugs.get(lane.name) ?? new Set<string | null>()).add(lane.slug)
      )
    }
  }
  return [...laneToRoleToRanges].map(([name, roleToRanges]) => {
    // A link has exactly one target (ADR 0011), so a lane whose ranges sit
    // on different pages stays plain text.
    const slugs = [...(laneToSlugs.get(name) ?? [])]
    return {
      name,
      slug: slugs.length === 1 ? slugs[0] : null,
      rows: [...roleToRanges]
        .sort(
          ([first], [second]) => Number(first !== '') - Number(second !== '')
        )
        .map(([role, ranges]) => ({ role, ranges })),
    }
  })
}

export function buildOfficeChartColumns(
  memberships: PersonPrintedRangesMembershipData[],
  recordColumnKeys: string[],
  parliaments: ParliamentData[],
  legislativeAssemblies: LegislativeAssemblyData[]
): OfficeChartColumn[] {
  const chartRanges = getOfficeChartRanges(memberships)
  const columnKeys = new Set([
    ...chartRanges.map((chartRange) =>
      getOfficeChartColumnKey(
        chartRange.parliamentNumber,
        legislativeAssemblies.length === 0
          ? null
          : chartRange.legislativeAssemblyElectionYear
      )
    ),
    ...recordColumnKeys,
  ])
  const candidates = getOfficeChartColumnCandidates(
    parliaments,
    legislativeAssemblies
  )
  const touchedIndexes = candidates.flatMap((candidate, index) =>
    columnKeys.has(
      getOfficeChartColumnKey(
        candidate.parliamentNumber,
        candidate.legislativeAssemblyElectionYear
      )
    )
      ? [index]
      : []
  )
  const firstRangeDay = Math.min(
    ...chartRanges.map((chartRange) =>
      getDay(chartRange.range.first_print.sitting_date)
    )
  )
  const lastRangeDay = Math.max(
    ...chartRanges.map((chartRange) =>
      getDay(chartRange.range.last_print.sitting_date)
    )
  )
  const columns = candidates.slice(
    Math.min(...touchedIndexes),
    Math.max(...touchedIndexes) + 1
  )
  return columns.map((column, index) => ({
    ...column,
    firstDay:
      index === 0 ? Math.min(column.firstDay, firstRangeDay) : column.firstDay,
    lastDay:
      index === columns.length - 1
        ? Math.max(column.lastDay, lastRangeDay)
        : column.lastDay,
  }))
}

export function isOfficeChartSeatPrinted(
  party: string,
  constituencies: string[]
): boolean {
  const seatKey = constituencies.join(KEY_SEPARATOR)
  // a Nominated Member prints "Nominated Member of Parliament" as the party and
  // "Nominated Member" as the seat, so printing that seat would repeat the party
  return seatKey !== '' && !party.startsWith(seatKey)
}

function isSeatVacantBetween(
  earlierSeatEvents: SeatEvent[],
  laterSeatEvents: SeatEvent[]
): boolean {
  return (
    earlierSeatEvents[earlierSeatEvents.length - 1]?.kind ===
      SeatEventKind.VACATED ||
    laterSeatEvents[0]?.kind === SeatEventKind.ENTERED
  )
}

export function buildOfficeChartPartyLanes(
  memberships: PersonMembershipData[],
  columns: OfficeChartColumn[],
  membershipToPartyNote: Map<PersonMembershipData, PartyNote>,
  membershipToSeatNote = new Map<PersonMembershipData, SeatNote>()
): OfficeChartPartyLane[] {
  const columnKeyToIndex = new Map(
    columns.map((column, index) => [
      getOfficeChartColumnKey(
        column.parliamentNumber,
        column.legislativeAssemblyElectionYear
      ),
      index,
    ])
  )
  const keyToLane = new Map<string, OfficeChartPartyLane>()
  const sortedMemberships = [...memberships].sort(
    (first, second) =>
      first.parliament_number - second.parliament_number ||
      (first.legislative_assembly_election_year ?? 0) -
        (second.legislative_assembly_election_year ?? 0)
  )
  for (const membership of sortedMemberships) {
    const index = columnKeyToIndex.get(
      getOfficeChartColumnKey(
        membership.parliament_number,
        membership.legislative_assembly_election_year
      )
    )
    if (index === undefined) continue
    const laneKey = `${membership.party}${KEY_SEPARATOR}${membership.is_member}`
    const lane = keyToLane.get(laneKey) ?? {
      party: membership.party,
      isMember: membership.is_member,
      notes: [],
      seatRows: [],
    }
    keyToLane.set(laneKey, lane)
    const note = membershipToPartyNote.get(membership)
    if (
      note !== undefined &&
      !lane.notes.some((laneNote) => laneNote.number === note.number)
    ) {
      lane.notes.push(note)
    }
    const seatEvents = membershipToSeatNote.get(membership)?.events ?? []
    const seatKey = membership.constituencies.join(KEY_SEPARATOR)
    const seatRow = lane.seatRows.find(
      (row) => row.constituencies.join(KEY_SEPARATOR) === seatKey
    )
    if (seatRow === undefined) {
      lane.seatRows.push({
        constituencies: membership.constituencies,
        isPrinted: isOfficeChartSeatPrinted(
          membership.party,
          membership.constituencies
        ),
        spans: [
          {
            firstIndex: index,
            lastIndex: index,
            memberships: [membership],
            seatEvents: [...seatEvents],
          },
        ],
      })
      continue
    }
    const lastSpan = seatRow.spans[seatRow.spans.length - 1]
    // a Nominated Member's appointment ends with the Parliament, so the next
    // one is a new bar
    if (
      lane.party !== NOMINATED_MEMBER_PARTY &&
      lastSpan.lastIndex + 1 === index &&
      !isSeatVacantBetween(lastSpan.seatEvents, seatEvents)
    ) {
      lastSpan.lastIndex = index
      lastSpan.memberships.push(membership)
      lastSpan.seatEvents.push(...seatEvents)
    } else {
      seatRow.spans.push({
        firstIndex: index,
        lastIndex: index,
        memberships: [membership],
        seatEvents: [...seatEvents],
      })
    }
  }
  return [...keyToLane.values()]
}

export function getOfficeChartPercent(
  columns: OfficeChartColumn[],
  sittingDate: string
): number {
  const day = getDay(sittingDate)
  for (const [index, column] of columns.entries()) {
    if (day < column.firstDay) return (index / columns.length) * 100
    if (day <= column.lastDay) {
      const columnSpan = Math.max(
        column.lastDay - column.firstDay,
        DAY_MILLISECONDS
      )
      return (
        ((index + (day - column.firstDay) / columnSpan) / columns.length) * 100
      )
    }
  }
  return 100
}

export function getOfficeChartBarSpan(
  columns: OfficeChartColumn[],
  range: PrintedRangeData
): OfficeChartBarSpan {
  const left = getOfficeChartPercent(columns, range.first_print.sitting_date)
  const right = getOfficeChartPercent(columns, range.last_print.sitting_date)
  return { left, width: Math.max(right - left, 0) }
}

// One membership can hold a seat twice, so a span has two stretches when its
// member resigned and won the seat back in the same Parliament.
function getOfficeChartSeatStretches(
  seatEvents: SeatEvent[]
): OfficeChartSeatStretch[] {
  const stretches: OfficeChartSeatStretch[] = [{ entered: null, vacated: null }]
  for (const seatEvent of seatEvents) {
    const lastStretch = stretches[stretches.length - 1]
    if (seatEvent.kind === SeatEventKind.VACATED) {
      lastStretch.vacated = seatEvent
    } else if (lastStretch.vacated === null) {
      lastStretch.entered = seatEvent
    } else {
      stretches.push({ entered: seatEvent, vacated: null })
    }
  }
  return stretches
}

// A Nominated Member is appointed after a Parliament opens, so their bar ends
// at their sitting dates instead of the edges of its column.
function getOfficeChartSeatEnds(
  columns: OfficeChartColumn[],
  span: OfficeChartSeatSpan
): OfficeChartSeatEnds {
  const left = (span.firstIndex / columns.length) * 100
  const right = ((span.lastIndex + 1) / columns.length) * 100
  const [membership] = span.memberships
  if (
    membership.party !== NOMINATED_MEMBER_PARTY ||
    columns[span.firstIndex].lastDay === UNDATED_COLUMN_DAY
  ) {
    return { left, right }
  }
  return {
    left:
      membership.first_sitting_date === null
        ? left
        : getOfficeChartPercent(columns, membership.first_sitting_date),
    right:
      membership.last_sitting_date === null
        ? right
        : getOfficeChartPercent(columns, membership.last_sitting_date),
  }
}

// A by-election can follow the vacancy within days, so the later bar starts
// 2 px clear of the earlier one.
export function getOfficeChartSeatBarSpans(
  columns: OfficeChartColumn[],
  span: OfficeChartSeatSpan,
  trackWidth: number
): OfficeChartBarSpan[] {
  const percentPerPixel = trackWidth === 0 ? 0 : 100 / trackWidth
  const barSpans: OfficeChartBarSpan[] = []
  const ends = getOfficeChartSeatEnds(columns, span)
  let leftLimit = 0
  for (const { entered, vacated } of getOfficeChartSeatStretches(
    span.seatEvents
  )) {
    const left = Math.max(
      entered === null
        ? ends.left
        : getOfficeChartPercent(columns, entered.date),
      leftLimit
    )
    const right =
      vacated === null
        ? ends.right
        : getOfficeChartPercent(columns, vacated.date)
    const width = Math.max(right - left, 0)
    barSpans.push({ left, width })
    leftLimit =
      left +
      Math.max(width, BAR_MIN_WIDTH_PIXELS * percentPerPixel) +
      BAR_GAP_PIXELS * percentPerPixel
  }
  return barSpans
}

// A merge may cross sittings that print the holder under no title in the row,
// because the tooltip lists each run with its own dates. Bars keep their true
// dates even under WCAG 2.5.8's 24 px target, because a bar's place and length
// are the dates it shows.
export function mergeOfficeChartBarSpans(
  spans: OfficeChartBarSpan[],
  trackWidth: number
): number[][] {
  if (trackWidth === 0) return spans.map((_, index) => [index])
  const groups: number[][] = []
  let groupLeft = 0
  let groupRight = -Infinity
  let groupDrawnRight = -Infinity
  spans.forEach((span, index) => {
    const left = (span.left / 100) * trackWidth
    const width = (span.width / 100) * trackWidth
    const isShort = width < BAR_MIN_WIDTH_PIXELS
    const isGroupWidened =
      groupDrawnRight - groupRight > BAR_TOUCH_TOLERANCE_PIXELS
    if (
      groups.length > 0 &&
      left - groupDrawnRight < BAR_GAP_PIXELS &&
      (isShort || isGroupWidened)
    ) {
      groups[groups.length - 1].push(index)
      groupRight = Math.max(groupRight, left + width)
      groupDrawnRight = Math.max(groupRight, groupLeft + BAR_MIN_WIDTH_PIXELS)
      return
    }
    groups.push([index])
    groupLeft = left
    groupRight = left + width
    groupDrawnRight = left + Math.max(width, BAR_MIN_WIDTH_PIXELS)
  })
  return groups
}

export function buildOfficeChartBars(
  columns: OfficeChartColumn[],
  chartRanges: OfficeChartRange[],
  trackWidth: number
): OfficeChartBar[] {
  const spans = chartRanges.map((chartRange) =>
    getOfficeChartBarSpan(columns, chartRange.range)
  )
  return mergeOfficeChartBarSpans(spans, trackWidth).map((indexes) => {
    const left = spans[indexes[0]].left
    const right = Math.max(
      ...indexes.map((index) => spans[index].left + spans[index].width)
    )
    return {
      span: { left, width: right - left },
      chartRanges: indexes.map((index) => chartRanges[index]),
    }
  })
}

function getOfficeChartMisreadNoteTemplate(
  neighbourSide: OfficeMisreadNeighbourSide
): string {
  switch (neighbourSide) {
    case OfficeMisreadNeighbourSide.BOTH:
      return OFFICE_CHART_MISREAD_NOTE_BOTH_SIDES
    case OfficeMisreadNeighbourSide.BEFORE:
      return OFFICE_CHART_MISREAD_NOTE_BEFORE
    case OfficeMisreadNeighbourSide.AFTER:
      return OFFICE_CHART_MISREAD_NOTE_AFTER
  }
}

export function formatOfficeChartMisreadNote(
  officePrinted: string,
  misread: OfficeMisreadData
): string {
  return getOfficeChartMisreadNoteTemplate(misread.neighbour_side)
    .replace(OFFICE_CHART_MISREAD_NOTE_PRINTED_SLOT, officePrinted)
    .replace(
      OFFICE_CHART_MISREAD_NOTE_READING_SLOT,
      misread.neighbour_office_printed
    )
}

export function formatOfficeChartMinutesSentence(
  minutesTitle: MinutesTitleData,
  sittingCount: number
): string {
  if (sittingCount === 1) {
    return OFFICE_CHART_MINUTES_NOTE_ONE.replace(
      OFFICE_CHART_MINUTES_NOTE_MINUTES_SLOT,
      minutesTitle.office_printed
    )
  }
  return OFFICE_CHART_MINUTES_NOTE_SOME.replace(
    OFFICE_CHART_MINUTES_NOTE_COUNT_SLOT,
    minutesTitle.sitting_count.toLocaleString(NUMBER_LOCALE)
  )
    .replace(
      OFFICE_CHART_MINUTES_NOTE_TOTAL_SLOT,
      sittingCount.toLocaleString(NUMBER_LOCALE)
    )
    .replace(
      OFFICE_CHART_MINUTES_NOTE_MINUTES_SLOT,
      minutesTitle.office_printed
    )
}

export function formatOfficeChartNote(range: PrintedRangeData): string {
  const sentences: string[] = []
  if (range.misread !== null) {
    sentences.push(
      formatOfficeChartMisreadNote(range.office_printed, range.misread)
    )
  }
  if (range.minutes_titles.length > 0 && range.misread === null) {
    sentences.push(
      OFFICE_CHART_MINUTES_NOTE_OPENING.replace(
        OFFICE_CHART_MISREAD_NOTE_PRINTED_SLOT,
        range.office_printed
      )
    )
  }
  if (range.minutes_titles.length > 0) {
    sentences.push(OFFICE_CHART_MINUTES_NOTE_NAME)
  }
  for (const minutesTitle of range.minutes_titles) {
    sentences.push(
      formatOfficeChartMinutesSentence(minutesTitle, range.sitting_count)
    )
  }
  return sentences.join(OFFICE_CHART_NOTE_SEPARATOR)
}

function formatOfficeChartRangePeriod(range: PrintedRangeData): string {
  return getPrintedRangeSittingDates(range)
    .map(formatSittingDate)
    .join(RANGE_SEPARATOR)
}

export function getOfficeChartRangeText(
  chartRange: OfficeChartRange
): OfficeChartRangeText {
  return {
    title: chartRange.range.office_printed,
    period: formatOfficeChartRangePeriod(chartRange.range),
    parliament: formatParliament(chartRange.parliamentNumber),
    sittings: formatPrintedRangeSittingCount(chartRange.range.sitting_count),
    note: formatOfficeChartNote(chartRange.range),
  }
}

function formatOfficeChartPrintingLine(range: PrintedRangeData): string {
  return OFFICE_CHART_PRINTING_LINE.replace(
    OFFICE_CHART_PRINTING_LINE_DATES_SLOT,
    formatOfficeChartRangePeriod(range)
  ).replace(
    OFFICE_CHART_PRINTING_LINE_SITTINGS_SLOT,
    formatPrintedRangeSittingCount(range.sitting_count)
  )
}

function formatOfficeChartMergedMinutesSentences(
  ranges: PrintedRangeData[]
): string[] {
  const minutesToCount = new Map<string, number>()
  for (const range of ranges) {
    for (const minutesTitle of range.minutes_titles) {
      minutesToCount.set(
        minutesTitle.office_printed,
        (minutesToCount.get(minutesTitle.office_printed) ?? 0) +
          minutesTitle.sitting_count
      )
    }
  }
  const sittingCount = ranges.reduce(
    (total, range) => total + range.sitting_count,
    0
  )
  return [...minutesToCount].map(([officePrinted, count]) =>
    formatOfficeChartMinutesSentence(
      { office_printed: officePrinted, sitting_count: count },
      sittingCount
    )
  )
}

// runs can overlap, so the last run is not always the one that ends latest
function formatOfficeChartMergedPeriod(ranges: PrintedRangeData[]): string {
  const firstSittingDate = ranges[0].first_print.sitting_date
  const lastSittingDate = ranges
    .map((range) => range.last_print.sitting_date)
    .reduce((latest, sittingDate) =>
      sittingDate > latest ? sittingDate : latest
    )
  return (
    firstSittingDate === lastSittingDate
      ? [firstSittingDate]
      : [firstSittingDate, lastSittingDate]
  )
    .map(formatSittingDate)
    .join(RANGE_SEPARATOR)
}

// A merged bar names each title once, in the order it first appears, with each
// run under it. The sentence on a misspelt title's neighbours is left out,
// because those neighbours are listed in the same tooltip. The sentence naming
// the minutes comes once, before the first title's minutes sentences.
export function getOfficeChartMergedText(
  chartRanges: OfficeChartRange[]
): OfficeChartMergedText {
  const ranges = chartRanges.map((chartRange) => chartRange.range)
  const titleToRanges = new Map<string, PrintedRangeData[]>()
  for (const range of ranges) {
    titleToRanges.set(range.office_printed, [
      ...(titleToRanges.get(range.office_printed) ?? []),
      range,
    ])
  }
  const titleRangeGroups = [...titleToRanges]
  const minutesNameIndex = titleRangeGroups.findIndex(([, titleRanges]) =>
    titleRanges.some((range) => range.minutes_titles.length > 0)
  )
  return {
    label: OFFICE_CHART_MERGED_LABEL.replace(
      OFFICE_CHART_MERGED_LABEL_TITLES_SLOT,
      [...titleToRanges.keys()].join(OFFICE_CHART_MERGED_LABEL_SEPARATOR)
    ).replace(
      OFFICE_CHART_MERGED_LABEL_DATES_SLOT,
      formatOfficeChartMergedPeriod(ranges)
    ),
    parliaments: formatParliamentRuns(
      chartRanges.map((chartRange) => chartRange.parliamentNumber)
    ),
    printings: titleRangeGroups.map(([title, titleRanges], index) => ({
      title,
      lines: [
        ...titleRanges.map(formatOfficeChartPrintingLine),
        ...(index === minutesNameIndex ? [OFFICE_CHART_MINUTES_NOTE_NAME] : []),
        ...formatOfficeChartMergedMinutesSentences(titleRanges),
      ],
    })),
    note: titleToRanges.size > 1 ? OFFICE_CHART_MERGED_NOTE : '',
  }
}

function formatOfficeChartSeatPeriods(span: OfficeChartSeatSpan): string[] {
  const sittingDates = span.memberships
    .flatMap((membership) => [
      membership.first_sitting_date,
      membership.last_sitting_date,
    ])
    .filter((sittingDate) => sittingDate !== null)
    .sort()
  if (sittingDates.length === 0) return []
  return getOfficeChartSeatStretches(span.seatEvents).map(
    ({ entered, vacated }) => {
      const first = entered
        ? formatSeatEventPeriodDate(entered)
        : formatSittingDate(sittingDates[0])
      const last = vacated
        ? formatSeatEventPeriodDate(vacated)
        : formatSittingDate(sittingDates[sittingDates.length - 1])
      return (first === last ? [first] : [first, last]).join(RANGE_SEPARATOR)
    }
  )
}

function formatOfficeChartSeatAttendance(
  memberships: PersonMembershipData[]
): string {
  const presentCount = memberships.reduce(
    (total, membership) => total + membership.present_count,
    0
  )
  const sittingCount = memberships.reduce(
    (total, membership) =>
      total + membership.present_count + membership.absent_count,
    0
  )
  if (sittingCount === 0) return ''
  return OFFICE_CHART_ATTENDANCE.replace(
    OFFICE_CHART_ATTENDANCE_PRESENT_SLOT,
    presentCount.toLocaleString(NUMBER_LOCALE)
  ).replace(
    OFFICE_CHART_ATTENDANCE_SITTINGS_SLOT,
    formatPrintedRangeSittingCount(sittingCount)
  )
}

function formatOfficeChartSeatAddresses(
  memberships: PersonMembershipData[]
): string {
  const addressCount = memberships.reduce(
    (total, membership) => total + membership.address_count,
    0
  )
  if (addressCount === 0) return ''
  return OFFICE_CHART_ADDRESSES.replace(
    OFFICE_CHART_ADDRESSES_SLOT,
    addressCount.toLocaleString(NUMBER_LOCALE)
  )
}

function formatOfficeChartSeatParliaments(
  memberships: PersonMembershipData[],
  legislativeAssemblies: LegislativeAssemblyData[]
): string {
  const termLabels = memberships
    .filter(
      (membership) => membership.legislative_assembly_election_year !== null
    )
    .map((membership) =>
      formatMembershipParliament(membership, legislativeAssemblies)
    )
  const parliamentNumbers = memberships
    .filter(
      (membership) => membership.legislative_assembly_election_year === null
    )
    .map((membership) => membership.parliament_number)
  return [
    ...termLabels,
    ...(parliamentNumbers.length === 0
      ? []
      : [formatParliamentRuns(parliamentNumbers)]),
  ].join(OFFICE_CHART_SEAT_SEPARATOR)
}

export function getOfficeChartSeatText(
  lane: OfficeChartPartyLane,
  row: OfficeChartSeatRow,
  span: OfficeChartSeatSpan,
  legislativeAssemblies: LegislativeAssemblyData[]
): OfficeChartSeatText {
  const title = lane.isMember
    ? lane.party
    : `${lane.party}${OFFICE_CHART_NOT_A_MEMBER_SUFFIX}`
  const seat = row.isPrinted
    ? row.constituencies.join(OFFICE_CHART_SEAT_SEPARATOR)
    : ''
  const label =
    seat === '' ? title : `${title}${OFFICE_CHART_SEAT_SEPARATOR}${seat}`
  const periods = formatOfficeChartSeatPeriods(span)
  return {
    barLabels:
      periods.length > 1
        ? periods.map(
            (period) => `${label}${OFFICE_CHART_SEAT_SEPARATOR}${period}`
          )
        : [label],
    title,
    seat,
    periods,
    parliaments: formatOfficeChartSeatParliaments(
      span.memberships,
      legislativeAssemblies
    ),
    sittings:
      formatOfficeChartSeatAttendance(span.memberships) ||
      formatOfficeChartSeatAddresses(span.memberships),
  }
}

export function formatOfficeChartParliament(
  parliamentNumber: number,
  legislativeAssemblyElectionYear: number | null
): string {
  if (legislativeAssemblyElectionYear !== null)
    return String(legislativeAssemblyElectionYear)
  return parliamentNumber === LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
    ? OFFICE_CHART_ASSEMBLY_LABEL
    : String(parliamentNumber)
}

export function fitOfficeChartLabels(
  labelWidths: number[],
  trackWidth: number
): OfficeChartLabelFit[] {
  const columnWidth = trackWidth / labelWidths.length
  let lastVisibleRight = -Infinity
  return labelWidths.map((labelWidth, index) => {
    const middle = (index + 0.5) * columnWidth
    const centredLeft = middle - labelWidth / 2
    const align =
      centredLeft < 0
        ? OfficeChartLabelAlign.START
        : centredLeft + labelWidth > trackWidth
          ? OfficeChartLabelAlign.END
          : OfficeChartLabelAlign.CENTRE
    const left =
      align === OfficeChartLabelAlign.START
        ? 0
        : align === OfficeChartLabelAlign.END
          ? trackWidth - labelWidth
          : centredLeft
    const isVisible =
      labelWidth > 0 &&
      left >= lastVisibleRight + LABEL_GAP_PIXELS &&
      left >= -LABEL_LEFT_SLACK_PIXELS &&
      left + labelWidth <= trackWidth + LABEL_RIGHT_SLACK_PIXELS
    if (isVisible) lastVisibleRight = left + labelWidth
    return { align, isVisible }
  })
}
