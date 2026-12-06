import type {
  MinutesTitleData,
  OfficeMisreadData,
  PrintedRangeData,
} from '@/api/offices/getOffices'
import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import type { PersonMembershipData } from '@/api/people/getPerson'
import type { PersonPrintedRangesMembershipData } from '@/api/people/getPersonPrintedRanges'
import {
  LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
  NUMBER_LOCALE,
  RANGE_SEPARATOR,
} from '@/constants/constants'
import { OfficeMisreadNeighbourSide } from '@/constants/offices/enums'
import {
  OFFICE_CHART_ASSEMBLY_GAP_NOTE,
  OFFICE_CHART_ASSEMBLY_LABEL,
  OFFICE_CHART_ASSEMBLY_PARTY_NOTE,
  OFFICE_CHART_ASSEMBLY_PARTY_NOTE_NUMBER_SLOT,
  OFFICE_CHART_ATTENDANCE,
  OFFICE_CHART_ATTENDANCE_PRESENT_SLOT,
  OFFICE_CHART_ATTENDANCE_SITTINGS_SLOT,
  OFFICE_CHART_MINUTES_NOTE_COUNT_SLOT,
  OFFICE_CHART_MINUTES_NOTE_MINUTES_SLOT,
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
  OFFICE_CHART_SEAT_SEPARATOR,
} from '@/constants/people/constants'
import {
  formatParliament,
  formatParliamentRuns,
  formatSittingDate,
} from '@/lib/format'
import {
  formatPrintedRangeSittingCount,
  getPrintedRangeSittingDates,
} from '@/lib/memberTimeline'
import type { PartyNote } from '@/types/people/interfaces'

const DAY_MILLISECONDS = 86_400_000
const LABEL_GAP_PIXELS = 6
const LABEL_LEFT_SLACK_PIXELS = 1
const LABEL_RIGHT_SLACK_PIXELS = 2
const KEY_SEPARATOR = '|'
// NOTE: must match the bar's min-w-2 in ChartPersonRecord
const BAR_MIN_WIDTH_PIXELS = 8
const BAR_GAP_PIXELS = 2
const BAR_TOUCH_TOLERANCE_PIXELS = 0.01

export interface OfficeChartRange {
  range: PrintedRangeData
  parliamentNumber: number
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
  firstDay: number
  lastDay: number
}

export interface OfficeChartColumnSpan {
  firstIndex: number
  lastIndex: number
}

export interface OfficeChartSeatSpan extends OfficeChartColumnSpan {
  memberships: PersonMembershipData[]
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

export interface OfficeChartRangeText {
  title: string
  period: string
  parliament: string
  sittings: string
  note: string
}

export interface OfficeChartSeatText {
  label: string
  title: string
  seat: string
  period: string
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

export function getOfficeChartRanges(
  memberships: PersonPrintedRangesMembershipData[]
): OfficeChartRange[] {
  return memberships
    .flatMap((membership) =>
      membership.ranges.map((range) => ({
        range,
        parliamentNumber: membership.parliament_number,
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
  recordParliamentNumbers: number[],
  parliaments: ParliamentData[]
): OfficeChartColumn[] {
  const chartRanges = getOfficeChartRanges(memberships)
  const parliamentNumbers = [
    ...chartRanges.map((chartRange) => chartRange.parliamentNumber),
    ...recordParliamentNumbers,
  ]
  const lowestParliamentNumber = Math.min(...parliamentNumbers)
  const highestParliamentNumber = Math.max(...parliamentNumbers)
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
  const columnParliaments = parliaments
    .filter(
      (parliament) =>
        parliament.parliament_number >= lowestParliamentNumber &&
        parliament.parliament_number <= highestParliamentNumber
    )
    .sort((first, second) => first.parliament_number - second.parliament_number)
  return columnParliaments.map((parliament, index) => ({
    parliamentNumber: parliament.parliament_number,
    firstDay:
      index === 0
        ? Math.min(getDay(parliament.first_sitting_date), firstRangeDay)
        : getDay(parliament.first_sitting_date),
    lastDay:
      index === columnParliaments.length - 1
        ? Math.max(getDay(parliament.last_sitting_date), lastRangeDay)
        : getDay(parliament.last_sitting_date),
  }))
}

export function buildOfficeChartPartyLanes(
  memberships: PersonMembershipData[],
  columns: OfficeChartColumn[],
  membershipToPartyNote: Map<PersonMembershipData, PartyNote>
): OfficeChartPartyLane[] {
  const parliamentToIndex = new Map(
    columns.map((column, index) => [column.parliamentNumber, index])
  )
  const keyToLane = new Map<string, OfficeChartPartyLane>()
  const sortedMemberships = [...memberships].sort(
    (first, second) => first.parliament_number - second.parliament_number
  )
  for (const membership of sortedMemberships) {
    const index = parliamentToIndex.get(membership.parliament_number)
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
    const seatKey = membership.constituencies.join(KEY_SEPARATOR)
    const seatRow = lane.seatRows.find(
      (row) => row.constituencies.join(KEY_SEPARATOR) === seatKey
    )
    if (seatRow === undefined) {
      lane.seatRows.push({
        constituencies: membership.constituencies,
        // a Nominated Member prints "Nominated Member of Parliament" as the party and
        // "Nominated Member" as the seat, so printing that seat would repeat the party
        isPrinted: seatKey !== '' && !membership.party.startsWith(seatKey),
        spans: [
          { firstIndex: index, lastIndex: index, memberships: [membership] },
        ],
      })
      continue
    }
    const lastSpan = seatRow.spans[seatRow.spans.length - 1]
    if (lastSpan.lastIndex + 1 === index) {
      lastSpan.lastIndex = index
      lastSpan.memberships.push(membership)
    } else {
      seatRow.spans.push({
        firstIndex: index,
        lastIndex: index,
        memberships: [membership],
      })
    }
  }
  return [...keyToLane.values()]
}

export function formatOfficeChartAssemblyGapNote(
  columns: OfficeChartColumn[],
  partyLanes: OfficeChartPartyLane[]
): string {
  if (
    columns.length === 0 ||
    columns[0].parliamentNumber !== LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER ||
    partyLanes.length === 0 ||
    partyLanes.some((lane) =>
      lane.seatRows.some((row) =>
        row.spans.some((span) => span.firstIndex === 0)
      )
    )
  ) {
    return ''
  }
  const assemblyLastDay = columns[0].lastDay
  const assemblyPartyNote = partyLanes
    .flatMap((lane) => lane.notes)
    .find((note) =>
      note.partyAffiliations.some(
        (affiliation) => getDay(affiliation.started_on) <= assemblyLastDay
      )
    )
  if (assemblyPartyNote === undefined) return OFFICE_CHART_ASSEMBLY_GAP_NOTE
  return [
    OFFICE_CHART_ASSEMBLY_GAP_NOTE,
    OFFICE_CHART_ASSEMBLY_PARTY_NOTE.replace(
      OFFICE_CHART_ASSEMBLY_PARTY_NOTE_NUMBER_SLOT,
      String(assemblyPartyNote.number)
    ),
  ].join(OFFICE_CHART_NOTE_SEPARATOR)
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

export function separateOfficeChartBarSpans(
  spans: OfficeChartBarSpan[],
  trackWidth: number
): OfficeChartBarSpan[] {
  if (trackWidth === 0) return spans
  let previousRight = -Infinity
  let previousDrawnRight = -Infinity
  let isPreviousMoved = false
  let isMovedOffDate = false
  const separatedSpans = spans.map((span) => {
    const left = (span.left / 100) * trackWidth
    const width = (span.width / 100) * trackWidth
    if (
      isPreviousMoved &&
      previousDrawnRight - left > BAR_TOUCH_TOLERANCE_PIXELS
    ) {
      isMovedOffDate = true
    }
    // a range that carries on from the one before across a Parliament boundary keeps touching it
    const isApart = left - previousRight > BAR_TOUCH_TOLERANCE_PIXELS
    const drawnLeft = isApart
      ? Math.max(left, previousDrawnRight + BAR_GAP_PIXELS)
      : left
    previousRight = left + width
    previousDrawnRight = drawnLeft + Math.max(width, BAR_MIN_WIDTH_PIXELS)
    const isMoved = drawnLeft > left
    if (
      isMoved &&
      previousDrawnRight - trackWidth > BAR_TOUCH_TOLERANCE_PIXELS
    ) {
      isMovedOffDate = true
    }
    isPreviousMoved = isMoved
    return { left: (drawnLeft / trackWidth) * 100, width: span.width }
  })
  // spacing out a crowded row would draw its later ranges after their real dates
  return isMovedOffDate ? spans : separatedSpans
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
  for (const minutesTitle of range.minutes_titles) {
    sentences.push(
      formatOfficeChartMinutesSentence(minutesTitle, range.sitting_count)
    )
  }
  return sentences.join(OFFICE_CHART_NOTE_SEPARATOR)
}

export function getOfficeChartRangeText(
  chartRange: OfficeChartRange
): OfficeChartRangeText {
  return {
    title: chartRange.range.office_printed,
    period: getPrintedRangeSittingDates(chartRange.range)
      .map(formatSittingDate)
      .join(RANGE_SEPARATOR),
    parliament: formatParliament(chartRange.parliamentNumber),
    sittings: formatPrintedRangeSittingCount(chartRange.range.sitting_count),
    note: formatOfficeChartNote(chartRange.range),
  }
}

function formatOfficeChartSeatPeriod(
  memberships: PersonMembershipData[]
): string {
  const sittingDates = memberships
    .flatMap((membership) => [
      membership.first_sitting_date,
      membership.last_sitting_date,
    ])
    .filter((sittingDate) => sittingDate !== null)
    .sort()
  if (sittingDates.length === 0) return ''
  const firstSittingDate = sittingDates[0]
  const lastSittingDate = sittingDates[sittingDates.length - 1]
  return (
    firstSittingDate === lastSittingDate
      ? [firstSittingDate]
      : [firstSittingDate, lastSittingDate]
  )
    .map(formatSittingDate)
    .join(RANGE_SEPARATOR)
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

export function getOfficeChartSeatText(
  lane: OfficeChartPartyLane,
  row: OfficeChartSeatRow,
  span: OfficeChartSeatSpan
): OfficeChartSeatText {
  const title = lane.isMember
    ? lane.party
    : `${lane.party}${OFFICE_CHART_NOT_A_MEMBER_SUFFIX}`
  const seat = row.isPrinted
    ? row.constituencies.join(OFFICE_CHART_SEAT_SEPARATOR)
    : ''
  return {
    label:
      seat === '' ? title : `${title}${OFFICE_CHART_SEAT_SEPARATOR}${seat}`,
    title,
    seat,
    period: formatOfficeChartSeatPeriod(span.memberships),
    parliaments: formatParliamentRuns(
      span.memberships.map((membership) => membership.parliament_number)
    ),
    sittings: formatOfficeChartSeatAttendance(span.memberships),
  }
}

export function formatOfficeChartParliament(parliamentNumber: number): string {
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
