import type {
  GetAllMinistriesResponse,
  MinistryIndexEntryData,
  MinistryIndexHolderData,
  MinistryIndexRenameData,
} from '@/api/offices/getAllMinistries'
import type {
  MinistryPageHolderData,
  MinistryPrintedNameData,
  MinistryRenameData,
  MinistrySeeAlsoData,
} from '@/api/offices/getMinistry'
import type {
  LegislativeAssemblyData,
  ParliamentData,
} from '@/api/parliaments/getAllParliaments'
import { RANGE_SEPARATOR } from '@/constants/constants'
import {
  MINISTRY_ACTING_PREFIX,
  MINISTRY_DATE_SLOT,
  MINISTRY_EARLIER_NAME_SLOT,
  MINISTRY_HOLDER_ROLE_SEPARATOR,
  MINISTRY_LATER_NAME_SLOT,
  MINISTRY_NAME_LIST_OXFORD_LAST_SEPARATOR,
  MINISTRY_NAME_SLOT,
  MINISTRY_NOTE_DATE_IN_PREFIX,
  MINISTRY_NOTE_DATE_ON_PREFIX,
  MINISTRY_NOTE_MARKER_NAME_TEMPLATE,
  MINISTRY_NOTE_RENAME_TEMPLATE,
  MINISTRY_NUMBER_SLOT,
  MINISTRY_RENAMED_TEMPLATE,
  MINISTRY_ROLE_ORDER,
  MINISTRY_SEE_ALSO_FROM_OTHER_TEMPLATE,
  MINISTRY_SEE_ALSO_TO_OTHER_TEMPLATE,
  MINISTRY_SOURCE_REPORT_PATH_PREFIX,
  MINISTRY_SOURCE_SITE_HOST,
  MINISTRY_SOURCE_TEMPLATE,
  MINISTRY_VACANT_TEMPLATE,
  OXFORD_COMMA_NAME_COUNT,
} from '@/constants/ministries/constants'
import { MinistrySeeAlsoDirection } from '@/constants/offices/enums'
import {
  formatMonthYear,
  formatSittingDate,
  getNameListSeparator,
} from '@/lib/format'
import { findLegislativeAssembly } from '@/lib/legislativeAssemblies'
import type { OfficeChartColumn, OfficeChartRange } from '@/lib/officeChart'
import { getOfficeChartRanges } from '@/lib/officeChart'
import { format, parseISO } from 'date-fns'

const YEAR_FORMAT = 'yyyy'
const YEAR_TEXT_LENGTH = 4
const MONTH_TEXT_LENGTH = 7
const BLANK_ROLE = ''

export interface MinistryChartRow {
  holder: MinistryPageHolderData
  chartRanges: OfficeChartRange[]
}

export interface MinistryFootnote {
  number: number
  entry: MinistryIndexEntryData
}

export interface MinistryChartLane {
  role: string
  label: string
  rows: MinistryChartRow[]
}

function formatYear(isoDate: string): string {
  return format(parseISO(isoDate), YEAR_FORMAT)
}

function joinNames(names: string[]): string {
  return names
    .map((name, index) => {
      const isOxfordLast =
        names.length >= OXFORD_COMMA_NAME_COUNT && index === names.length - 1
      const separator = isOxfordLast
        ? MINISTRY_NAME_LIST_OXFORD_LAST_SEPARATOR
        : getNameListSeparator(index, names.length)
      return `${separator}${name}`
    })
    .join('')
}

function formatRoleGroupLine(role: string, names: string[]): string {
  const joinedNames = joinNames(names)
  if (!role.startsWith(MINISTRY_ACTING_PREFIX)) return joinedNames
  return `${joinedNames}${MINISTRY_HOLDER_ROLE_SEPARATOR}${role}`
}

export function formatMinistryHolderLines(
  holders: MinistryIndexHolderData[],
  isPrimeMinistersOffice: boolean
): string[] {
  if (isPrimeMinistersOffice) {
    return holders.map(
      (holder) =>
        `${holder.name}${MINISTRY_HOLDER_ROLE_SEPARATOR}${holder.role}`
    )
  }
  const roleToNames = new Map<string, string[]>()
  for (const holder of holders) {
    roleToNames.set(holder.role, [
      ...(roleToNames.get(holder.role) ?? []),
      holder.name,
    ])
  }
  return [...roleToNames].map(([role, names]) =>
    formatRoleGroupLine(role, names)
  )
}

export function formatMinistryVacancy(vacantSince: string): string {
  return MINISTRY_VACANT_TEMPLATE.replace(
    MINISTRY_DATE_SLOT,
    formatSittingDate(vacantSince)
  )
}

export function formatMinistryYears(
  firstSittingDate: string,
  lastSittingDate: string
): string {
  const firstYear = formatYear(firstSittingDate)
  const lastYear = formatYear(lastSittingDate)
  if (firstYear === lastYear) return firstYear
  return `${firstYear}${RANGE_SEPARATOR}${lastYear}`
}

export function formatEffectiveDatePrinted(
  effectiveDatePrinted: string
): string {
  if (effectiveDatePrinted.length === YEAR_TEXT_LENGTH) {
    return effectiveDatePrinted
  }
  if (effectiveDatePrinted.length === MONTH_TEXT_LENGTH) {
    return formatMonthYear(effectiveDatePrinted)
  }
  return formatSittingDate(effectiveDatePrinted)
}

export function formatMinistryRenameLine(rename: MinistryRenameData): string {
  return MINISTRY_RENAMED_TEMPLATE.replace(
    MINISTRY_NAME_SLOT,
    rename.name
  ).replace(
    MINISTRY_DATE_SLOT,
    formatEffectiveDatePrinted(rename.effective_date_printed)
  )
}

function getMinistryNoteDatePrefix(effectiveDatePrinted: string): string {
  const isReducedPrecision =
    effectiveDatePrinted.length === YEAR_TEXT_LENGTH ||
    effectiveDatePrinted.length === MONTH_TEXT_LENGTH
  return isReducedPrecision
    ? MINISTRY_NOTE_DATE_IN_PREFIX
    : MINISTRY_NOTE_DATE_ON_PREFIX
}

export function formatMinistryNoteRenameLine(
  rename: MinistryIndexRenameData
): string {
  return MINISTRY_NOTE_RENAME_TEMPLATE.replace(
    MINISTRY_EARLIER_NAME_SLOT,
    rename.earlier_name
  )
    .replace(MINISTRY_LATER_NAME_SLOT, rename.later_name)
    .replace(
      MINISTRY_DATE_SLOT,
      `${getMinistryNoteDatePrefix(rename.effective_date_printed)}${formatEffectiveDatePrinted(rename.effective_date_printed)}`
    )
}

export function formatMinistryNoteMarkerName(
  number: number,
  name: string
): string {
  return MINISTRY_NOTE_MARKER_NAME_TEMPLATE.replace(
    MINISTRY_NUMBER_SLOT,
    String(number)
  ).replace(MINISTRY_NAME_SLOT, name)
}

export function getMinistrySourceReportSlug(sourceUrl: string): string | null {
  const url = new URL(sourceUrl)
  if (
    url.hostname !== MINISTRY_SOURCE_SITE_HOST ||
    !url.pathname.startsWith(MINISTRY_SOURCE_REPORT_PATH_PREFIX)
  ) {
    return null
  }
  return decodeURIComponent(
    url.pathname.slice(MINISTRY_SOURCE_REPORT_PATH_PREFIX.length)
  )
}

export function getMinistryNoteId(number: number): string {
  return `ministry-note-${number}`
}

export function getMinistryFootnotes(
  response: GetAllMinistriesResponse
): MinistryFootnote[] {
  return [
    ...response.ministries,
    ...response.portfolios,
    ...response.offices,
    ...response.former_ministries,
    ...response.former_offices,
  ]
    .filter((entry) => entry.renames.length > 0)
    .map((entry, index) => ({ number: index + 1, entry }))
}

function getMinistrySeeAlsoTemplate(
  direction: MinistrySeeAlsoDirection
): string {
  switch (direction) {
    case MinistrySeeAlsoDirection.TO_OTHER:
      return MINISTRY_SEE_ALSO_TO_OTHER_TEMPLATE
    case MinistrySeeAlsoDirection.FROM_OTHER:
      return MINISTRY_SEE_ALSO_FROM_OTHER_TEMPLATE
  }
}

export function formatMinistrySeeAlsoLine(
  seeAlso: MinistrySeeAlsoData
): string {
  return getMinistrySeeAlsoTemplate(seeAlso.direction)
    .replace(MINISTRY_NAME_SLOT, seeAlso.name)
    .replace(
      MINISTRY_DATE_SLOT,
      formatEffectiveDatePrinted(seeAlso.effective_date_printed)
    )
}

export function formatMinistrySourceLine(sourceTitle: string): string {
  return MINISTRY_SOURCE_TEMPLATE.replace(MINISTRY_NAME_SLOT, sourceTitle)
}

export function getMinistryChartLaneLabel(
  role: string,
  pageName: string
): string {
  return role === BLANK_ROLE ? pageName : role
}

export function formatMinistryNamePeriod(
  printedName: MinistryPrintedNameData
): string {
  const { first_sitting_date: firstSittingDate } = printedName
  const { last_sitting_date: lastSittingDate } = printedName
  if (firstSittingDate === lastSittingDate) {
    return formatSittingDate(firstSittingDate)
  }
  return `${formatSittingDate(firstSittingDate)}${RANGE_SEPARATOR}${formatSittingDate(lastSittingDate)}`
}

export function getMinistryNameParliamentNumbers(
  printedName: MinistryPrintedNameData,
  parliaments: ParliamentData[]
): number[] {
  const firstTime = parseISO(printedName.first_sitting_date).getTime()
  const lastTime = parseISO(printedName.last_sitting_date).getTime()
  return parliaments
    .filter(
      (parliament) =>
        parseISO(parliament.first_sitting_date).getTime() <= lastTime &&
        parseISO(parliament.last_sitting_date).getTime() >= firstTime
    )
    .map((parliament) => parliament.parliament_number)
    .sort((first, second) => first - second)
}

export function buildMinistryChartYearLabels(
  columns: OfficeChartColumn[],
  parliaments: ParliamentData[],
  legislativeAssemblies: LegislativeAssemblyData[]
): string[] {
  const parliamentNumberToFirstSittingDate = new Map(
    parliaments.map((parliament) => [
      parliament.parliament_number,
      parliament.first_sitting_date,
    ])
  )
  return columns.map((column) => {
    const legislativeAssembly =
      column.legislativeAssemblyElectionYear === null
        ? undefined
        : findLegislativeAssembly(
            legislativeAssemblies,
            column.legislativeAssemblyElectionYear
          )
    return formatYear(
      legislativeAssembly?.first_sitting_date ??
        parliamentNumberToFirstSittingDate.get(column.parliamentNumber)!
    )
  })
}

function getMinistryRoleRank(role: string): number {
  if (role === BLANK_ROLE) return MINISTRY_ROLE_ORDER.length
  const orderIndex = (MINISTRY_ROLE_ORDER as readonly string[]).indexOf(role)
  return orderIndex === -1 ? MINISTRY_ROLE_ORDER.length - 1 : orderIndex
}

function compareMinistryRoles(first: string, second: string): number {
  return (
    getMinistryRoleRank(first) - getMinistryRoleRank(second) ||
    first.localeCompare(second)
  )
}

function compareMinistryChartRows(
  first: MinistryChartRow,
  second: MinistryChartRow
): number {
  return (
    first.chartRanges[0].range.first_print.sitting_date.localeCompare(
      second.chartRanges[0].range.first_print.sitting_date
    ) || first.holder.name.localeCompare(second.holder.name)
  )
}

function getRoleToChartRanges(
  chartRanges: OfficeChartRange[]
): Map<string, OfficeChartRange[]> {
  const roleToChartRanges = new Map<string, OfficeChartRange[]>()
  for (const chartRange of chartRanges) {
    for (const lane of chartRange.range.lanes) {
      roleToChartRanges.set(lane.role, [
        ...(roleToChartRanges.get(lane.role) ?? []),
        chartRange,
      ])
    }
  }
  return roleToChartRanges
}

export function buildMinistryChartLanes(
  holders: MinistryPageHolderData[],
  pageName: string
): MinistryChartLane[] {
  const roleToRows = new Map<string, MinistryChartRow[]>()
  for (const holder of holders) {
    const roleToChartRanges = getRoleToChartRanges(
      getOfficeChartRanges(holder.memberships)
    )
    for (const [role, chartRanges] of roleToChartRanges) {
      roleToRows.set(role, [
        ...(roleToRows.get(role) ?? []),
        { holder, chartRanges },
      ])
    }
  }
  return [...roleToRows]
    .sort(([first], [second]) => compareMinistryRoles(first, second))
    .map(([role, rows]) => ({
      role,
      label: getMinistryChartLaneLabel(role, pageName),
      rows: [...rows].sort(compareMinistryChartRows),
    }))
}
