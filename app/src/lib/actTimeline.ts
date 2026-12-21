import type {
  ActEntryBillData,
  ActEntryData,
  ActEntryLinkedBillData,
  ActEntryReportData,
} from '@/api/acts/getAct'
import type { SelectCommitteeReportData } from '@/api/reports/getReport'
import {
  ALL_EVENTS_TAB,
  LEGACY_LEGISLATION_KIND,
} from '@/constants/acts/constants'
import { ActEventKind } from '@/constants/acts/enums'
import {
  APPENDIX_LABEL,
  DEBATE_LABEL,
  FIRST_READING_LABEL,
  READING_LABEL_SEPARATOR,
  SECOND_READING_CONTINUED_LABEL,
  SECOND_READING_LABEL,
  SELECT_COMMITTEE_REPORT_LABEL,
  THIRD_READING_CONTINUED_LABEL,
  THIRD_READING_LABEL,
} from '@/constants/bills/constants'
import { ActHistoryEntryKind, BillStage } from '@/constants/bills/enums'
import {
  formatCount,
  LEADING_THE_PATTERN,
  sortBySittingDateOldestFirst,
} from '@/lib/utils'

const CHAPTER_PATTERN = /\(chapter [^)]*\)/gi
const PUNCTUATION_PATTERN = /[,.]/g
const WHITESPACE_PATTERN = /\s+/g
const TRAILING_YEAR_PATTERN = /\s+(of\s+)?\d{4}$/i
const ORDINANCE_PATTERN = /\bordinance\b/gi
const APPENDIX_TITLE_PATTERN = /^appendix\b/i

const ORIGINAL_KINDS = new Set<ActHistoryEntryKind>([
  ActHistoryEntryKind.ACT,
  ActHistoryEntryKind.ORDINANCE,
  ActHistoryEntryKind.OTHER,
])

const ACT_EVENT_KINDS = new Set<string>(Object.values(ActEventKind))

export type ActEvent =
  | {
      kind: ActEventKind.READING
      bill: ActEntryLinkedBillData
      entryOrdinal: number | null
      report: ActEntryReportData
      label: string
      isNewestReading: boolean
      isLapsedBillNewest: boolean
      billTextUrl: string | null
    }
  | {
      kind: ActEventKind.READING
      entryOrdinal: number | null
      selectCommitteeReport: SelectCommitteeReportData
      billTitle: string
      isLapsedBillNewest: boolean
    }
  | {
      kind: ActEventKind.IN_FORCE | ActEventKind.REVISED_EDITION
      entry: ActEntryData
    }

export type ReadingActEvent = Extract<ActEvent, { kind: ActEventKind.READING }>

export type ActLawGroup =
  | { entry: ActEntryData; readings: ReadingActEvent[] }
  | { entry: null; bill: ActEntryBillData; readings: ReadingActEvent[] }

export type ActGroup =
  ActLawGroup | { entry: null; bill: null; readings: [ReadingActEvent] }

interface DatedActGroup {
  date: string
  group: ActGroup
}

export type ActEventTab = ActEventKind | typeof ALL_EVENTS_TAB

function getReports(entry: ActEntryData): ActEntryReportData[] {
  return entry.bill?.reports ?? []
}

function getFirstReportDate(entry: ActEntryData): string | null {
  return (
    sortBySittingDateOldestFirst(getReports(entry))[0]?.sitting_date ?? null
  )
}

export function normaliseLawName(title: string): string {
  return title
    .replace(CHAPTER_PATTERN, '')
    .replace(PUNCTUATION_PATTERN, '')
    .replace(WHITESPACE_PATTERN, ' ')
    .trim()
    .replace(TRAILING_YEAR_PATTERN, '')
    .replace(LEADING_THE_PATTERN, '')
    .replace(ORDINANCE_PATTERN, 'act')
    .toLowerCase()
}

function isActEventKind(value: string): value is ActEventKind {
  return ACT_EVENT_KINDS.has(value)
}

// NOTE: one label per report, worked out in date order. A report the record names no reading for reads "Debate", or "Second reading continued" once a second reading has opened and not yet been agreed. A report with the third reading order or the passing line reads "Third reading", and once an order has opened with no passing line, later reports read "Third reading continued". A report whose printed title begins APPENDIX and names no reading reads "Appendix", the record's own word, because it holds tables printed with the debate, not a reading.
export function getReportLabels(
  reports: Pick<ActEntryReportData, 'stages' | 'title'>[]
): string[] {
  let isSecondReadingOpen = false
  let isSecondReadingAgreed = false
  let isThirdReadingOpen = false
  let isThirdReadingPassed = false
  return reports.map((report) => {
    const stages = new Set(report.stages)
    const isContinued = isSecondReadingOpen && !isSecondReadingAgreed
    const isThirdReadingContinued = isThirdReadingOpen && !isThirdReadingPassed
    const labels: string[] = []
    if (stages.has(BillStage.FIRST_READING)) labels.push(FIRST_READING_LABEL)
    if (stages.has(BillStage.SECOND_READING_ORDER)) {
      labels.push(SECOND_READING_LABEL)
    } else if (stages.has(BillStage.SECOND_READING_AGREED)) {
      labels.push(
        isContinued ? SECOND_READING_CONTINUED_LABEL : SECOND_READING_LABEL
      )
    }
    if (
      stages.has(BillStage.THIRD_READING_ORDER) ||
      stages.has(BillStage.THIRD_READING)
    ) {
      labels.push(
        isThirdReadingContinued
          ? THIRD_READING_CONTINUED_LABEL
          : THIRD_READING_LABEL
      )
    }
    if (labels.length === 0) {
      if (APPENDIX_TITLE_PATTERN.test(report.title)) {
        labels.push(APPENDIX_LABEL)
      } else if (isThirdReadingContinued) {
        labels.push(THIRD_READING_CONTINUED_LABEL)
      } else {
        labels.push(isContinued ? SECOND_READING_CONTINUED_LABEL : DEBATE_LABEL)
      }
    }
    if (stages.has(BillStage.SECOND_READING_ORDER)) isSecondReadingOpen = true
    if (stages.has(BillStage.SECOND_READING_AGREED)) {
      isSecondReadingAgreed = true
    }
    if (stages.has(BillStage.THIRD_READING_ORDER)) isThirdReadingOpen = true
    if (stages.has(BillStage.THIRD_READING)) isThirdReadingPassed = true
    return labels.join(READING_LABEL_SEPARATOR)
  })
}

export function getFirstReadingIndex(
  reportsOldestFirst: Pick<ActEntryReportData, 'stages'>[]
): number {
  return reportsOldestFirst.findIndex((report) =>
    report.stages.includes(BillStage.FIRST_READING)
  )
}

// NOTE: the record prints the In force date; "backdated" is our reading beside it, never in its place (ADR 0006).
export function isEntryBackdated(entry: ActEntryData): boolean {
  const firstReportDate = getFirstReportDate(entry)
  return (
    entry.commencement_date !== null &&
    firstReportDate !== null &&
    entry.commencement_date < firstReportDate
  )
}

function getReadingEventDate(event: ReadingActEvent): string {
  return 'selectCommitteeReport' in event
    ? event.selectCommitteeReport.presentation_date
    : event.report.sitting_date
}

// NOTE: a Bill that lapsed has no "+N Acts" note, and its newest row of any kind, a Select Committee report included, carries Lapsed instead.
function getBillEventsOldestFirst(
  bill: ActEntryLinkedBillData,
  entryOrdinal: number | null,
  isLapsed: boolean
): ReadingActEvent[] {
  const reports = sortBySittingDateOldestFirst(bill.reports)
  const labels = getReportLabels(reports)
  const firstReadingIndex = getFirstReadingIndex(reports)
  const readings = reports.map((report, index): ReadingActEvent => ({
    kind: ActEventKind.READING,
    bill,
    entryOrdinal,
    report,
    label: labels[index],
    isNewestReading: !isLapsed && index === reports.length - 1,
    isLapsedBillNewest: false,
    billTextUrl: index === firstReadingIndex ? bill.bill_text_url : null,
  }))
  const selectCommitteeEvents = bill.select_committee_reports.map(
    (selectCommitteeReport): ReadingActEvent => ({
      kind: ActEventKind.READING,
      entryOrdinal,
      selectCommitteeReport,
      billTitle: bill.title,
      isLapsedBillNewest: false,
    })
  )
  const events = [...selectCommitteeEvents, ...readings].sort((a, b) =>
    getReadingEventDate(a).localeCompare(getReadingEventDate(b))
  )
  const newestEvent = events[events.length - 1]
  if (isLapsed && newestEvent !== undefined) {
    newestEvent.isLapsedBillNewest = true
  }
  return events
}

function sortReadingsOldestFirst(
  readings: ReadingActEvent[]
): ReadingActEvent[] {
  return [...readings].sort((a, b) =>
    getReadingEventDate(a).localeCompare(getReadingEventDate(b))
  )
}

function getLapsedBillEventsOldestFirst(
  bills: ActEntryBillData[],
  entries: ActEntryData[]
): ReadingActEvent[] {
  // NOTE: API answers are cached for an hour, so just after a release one can arrive without lapsed_bills
  const lapsedBills = [
    ...entries.flatMap((entry) => entry.bill?.lapsed_bills ?? []),
    ...bills.flatMap((bill) => bill.lapsed_bills ?? []),
  ]
  return sortReadingsOldestFirst(
    lapsedBills.flatMap((bill) => getBillEventsOldestFirst(bill, null, true))
  )
}

// NOTE: Bills with no entry list their readings by date, so two Bills before the House at once interleave. A Bill that lapsed does the same, wherever the Bill that passed in its place stands.
function getReadingsWithoutEntryOldestFirst(
  bills: ActEntryBillData[],
  entries: ActEntryData[]
): ReadingActEvent[] {
  return sortReadingsOldestFirst([
    ...bills.flatMap((bill) => getBillEventsOldestFirst(bill, null, false)),
    ...getLapsedBillEventsOldestFirst(bills, entries),
  ])
}

export function getEntryEvent(
  entry: ActEntryData
): Extract<ActEvent, { entry: ActEntryData }> {
  return {
    kind:
      entry.kind === ActHistoryEntryKind.REVISED_EDITION
        ? ActEventKind.REVISED_EDITION
        : ActEventKind.IN_FORCE,
    entry,
  }
}

function getEntryEventsOldestFirst(entry: ActEntryData): ActEvent[] {
  const readingEvents =
    entry.bill === null
      ? []
      : getBillEventsOldestFirst(entry.bill, entry.ordinal, false)
  return [...readingEvents, getEntryEvent(entry)]
}

// NOTE: every reading and every entry is one event, newest first by its own date, so a backdated In force falls below its readings. An entry the record gives no date sits just above the entry before it in the record. On one date, a later entry comes first, and an entry's own event comes above its readings. The Bills linked to the Act itself, for an Act the record gives no history, come after every entry.
export function getActEventsNewestFirst(
  entries: ActEntryData[],
  billsWithoutEntry: ActEntryBillData[]
): ActEvent[] {
  let previousEntryDate = ''
  const datedEvents = [...entries]
    .sort((a, b) => a.ordinal - b.ordinal)
    .flatMap((entry) => {
      const entryDate = entry.commencement_date ?? previousEntryDate
      previousEntryDate = entryDate
      return getEntryEventsOldestFirst(entry).map((event) => ({
        event,
        date:
          event.kind === ActEventKind.READING
            ? getReadingEventDate(event)
            : entryDate,
      }))
    })
  const billEvents = getReadingsWithoutEntryOldestFirst(
    billsWithoutEntry,
    entries
  ).map((event) => ({ event, date: getReadingEventDate(event) }))
  return [...datedEvents, ...billEvents]
    .map((datedEvent, recordIndex) => ({ ...datedEvent, recordIndex }))
    .sort(
      (a, b) => b.date.localeCompare(a.date) || b.recordIndex - a.recordIndex
    )
    .map(({ event }) => event)
}

// NOTE: a sitting can hold more than one report on a Bill, such as an appendix or, for a Supply Bill, a budget debate, so the heading takes the reading the record names on the last day, and of two readings on one report the later.
export function getBillGroupHeading(readingsNewestFirst: ReadingActEvent[]): {
  date: string
  label: string
} {
  const date = getReadingEventDate(readingsNewestFirst[0])
  const labels = readingsNewestFirst.flatMap((reading) =>
    'report' in reading && reading.report.sitting_date === date
      ? [{ label: reading.label, stageCount: reading.report.stages.length }]
      : []
  )
  const label =
    (labels.find(({ stageCount }) => stageCount > 0) ?? labels[0])?.label ??
    SELECT_COMMITTEE_REPORT_LABEL
  return { date, label: label.split(READING_LABEL_SEPARATOR).slice(-1)[0] }
}

// NOTE: a Supply Bill's budget debates name no reading and differ only by title, such as "BUDGET, MINISTRY OF LAW", so under a Bill with no entry such a report goes by its own title.
export function isReadingNamedByTitle(
  reading: Extract<ReadingActEvent, { report: ActEntryReportData }>
): boolean {
  return (
    reading.entryOrdinal === null &&
    reading.report.stages.length === 0 &&
    !reading.report.title.includes(reading.bill.title)
  )
}

// NOTE: the Act page groups by the entry that brought the law in force. Each group holds that entry and the readings of its Bill, newest first. Groups follow the entry order of the event list. A Bill linked to the Act itself, with no entry of its own, is a group of its readings that takes its place by the newest one's date. A Bill that lapsed made no law, so each of its readings is a row of its own that takes its place by date.
export function getActGroupsNewestFirst(
  entries: ActEntryData[],
  billsWithoutEntry: ActEntryBillData[]
): ActGroup[] {
  let previousEntryDate = ''
  const entryGroups: DatedActGroup[] = [...entries]
    .sort((a, b) => a.ordinal - b.ordinal)
    .map((entry) => {
      const date = entry.commencement_date ?? previousEntryDate
      previousEntryDate = date
      const readings =
        entry.bill === null
          ? []
          : getBillEventsOldestFirst(entry.bill, entry.ordinal, false).reverse()
      return { date, group: { entry, readings } }
    })
  const billGroups = billsWithoutEntry
    .map((bill) => ({
      bill,
      readings: getBillEventsOldestFirst(bill, null, false).reverse(),
    }))
    .filter(({ readings }) => readings.length > 0)
    .map(({ bill, readings }): DatedActGroup => ({
      date: getReadingEventDate(readings[0]),
      group: { entry: null, bill, readings },
    }))
  const lapsedReadingGroups = getLapsedBillEventsOldestFirst(
    billsWithoutEntry,
    entries
  ).map((reading): DatedActGroup => ({
    date: getReadingEventDate(reading),
    group: { entry: null, bill: null, readings: [reading] },
  }))
  return [...entryGroups, ...billGroups, ...lapsedReadingGroups]
    .map((datedGroup, recordIndex) => ({ ...datedGroup, recordIndex }))
    .sort(
      (a, b) => b.date.localeCompare(a.date) || b.recordIndex - a.recordIndex
    )
    .map(({ group }) => group)
}

export function countActEventsByKind(
  events: ActEvent[]
): Record<ActEventKind, number> {
  const counts = {
    [ActEventKind.READING]: 0,
    [ActEventKind.IN_FORCE]: 0,
    [ActEventKind.REVISED_EDITION]: 0,
  }
  for (const event of events) counts[event.kind] += 1
  return counts
}

export function getAvailableActEventKinds(
  counts: Record<ActEventKind, number>
): ActEventKind[] {
  return Object.values(ActEventKind).filter((kind) => counts[kind] > 0)
}

// NOTE: one tab at a time, All events when the address names none. An address naming several kinds, as the old checkboxes wrote, opens All events, and the old "legislation" opens In force.
export function parseActEventTab(
  kindParam: string | undefined,
  availableKinds: ActEventKind[]
): ActEventTab {
  const namedKinds = new Set(
    (kindParam ?? '')
      .split(',')
      .map((name) =>
        name === LEGACY_LEGISLATION_KIND ? ActEventKind.IN_FORCE : name
      )
      .filter(isActEventKind)
  )
  const [onlyKind] = namedKinds
  return namedKinds.size === 1 && availableKinds.includes(onlyKind)
    ? onlyKind
    : ALL_EVENTS_TAB
}

// NOTE: the Original is the earliest law that carries the Act's own name, once the year, punctuation and "Ordinance" for "Act" are set aside. The record's first entry is often an older law folded in later, or an amending Act, so it is not used.
export function findOriginalEntryOrdinal(
  actTitle: string,
  entries: ActEntryData[]
): number | null {
  const actName = normaliseLawName(actTitle)
  const namedEntries = getActEventsNewestFirst(entries, [])
    .filter((event) => event.kind !== ActEventKind.READING)
    .map((event) => event.entry)
    .filter(
      (entry) =>
        ORIGINAL_KINDS.has(entry.kind) &&
        normaliseLawName(entry.printed_title) === actName
    )
  return namedEntries[namedEntries.length - 1]?.ordinal ?? null
}

export function formatOtherActCount(actCount: number): string | null {
  const otherActCount = actCount - 1
  if (otherActCount < 1) return null
  return `Also changed ${formatCount(otherActCount, 'other Act', 'other Acts')}`
}

// NOTE: the Act page keeps the count short and puts the full sentence in a tooltip, because few readers care how many other Acts a Bill changed.
export function formatOtherActCountShort(
  actCount: number
): { label: string; note: string } | null {
  const otherActCount = actCount - 1
  if (otherActCount < 1) return null
  return {
    label: `+${formatCount(otherActCount, 'Act', 'Acts')}`,
    note: `This Bill also changed ${formatCount(otherActCount, 'other Act', 'other Acts')}.`,
  }
}
