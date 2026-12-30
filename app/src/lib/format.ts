import type {
  LegislativeAssemblyData,
  ParliamentData,
} from '@/api/parliaments/getAllParliaments'
import type { MembershipData } from '@/api/people/getAllPersons'
import type { ParliamentCountData } from '@/api/people/getPerson'
import {
  LEGISLATIVE_ASSEMBLY_LABEL,
  LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
  RANGE_SEPARATOR,
} from '@/constants/constants'
import {
  LEGISLATIVE_ASSEMBLY_PERSON_TITLE_SUFFIX,
  PERSON_TITLE_SUFFIX,
} from '@/constants/people/constants'
import { DatePrecision } from '@/constants/people/enums'
import { findLegislativeAssembly } from '@/lib/legislativeAssemblies'
import type { PartyAffiliationData, SeatEvent } from '@/types/people/interfaces'
import { format, parseISO } from 'date-fns'

const SITTING_DATE_FORMAT = 'd MMMM yyyy'
const SITTING_DAY_MONTH_FORMAT = 'd MMMM'
const MONTH_YEAR_FORMAT = 'MMMM yyyy'
const ISO_DATE_FORMAT = 'yyyy-MM-dd'
const WWW_PREFIX = /^www\./
const NAME_LIST_SEPARATOR = ', '
const NAME_LIST_LAST_SEPARATOR = ' and '
const NAME_LIST_OXFORD_LAST_SEPARATOR = ', and '
const OXFORD_COMMA_NAME_COUNT = 3
const MEMBERSHIP_LIST_SEPARATOR = ', '

export function getToday(): string {
  return format(new Date(), ISO_DATE_FORMAT)
}

export function formatSittingDate(sittingDate: string): string {
  return format(parseISO(sittingDate), SITTING_DATE_FORMAT)
}

// Parliament writes a start time as "10:30 AM" or "12:00 noon"
export function formatStartTime(startTime: string): string {
  return startTime
    .toLowerCase()
    .replace(/^0/, '')
    .replace(':00', '')
    .replace(':', '.')
}

export function formatCalendarDate(date: Date): string {
  return format(date, SITTING_DATE_FORMAT)
}

export function formatMonthYear(isoDate: string): string {
  return format(parseISO(isoDate), MONTH_YEAR_FORMAT)
}

export function formatSittingDayMonth(sittingDate: string): string {
  return format(parseISO(sittingDate), SITTING_DAY_MONTH_FORMAT)
}

export function formatParliament(parliamentNumber: number): string {
  return parliamentNumber === LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
    ? LEGISLATIVE_ASSEMBLY_LABEL
    : `Parliament ${parliamentNumber}`
}

// api/services/preview.py picks the same suffix for the server's title, so the
// two change together.
export function formatPersonTitleSuffix(
  parliamentCounts: ParliamentCountData[]
): string {
  const spokenParliamentNumbers = parliamentCounts
    .filter((parliamentCount) => parliamentCount.speech_count > 0)
    .map((parliamentCount) => parliamentCount.parliament_number)
  return spokenParliamentNumbers.length > 0 &&
    spokenParliamentNumbers.every(
      (parliamentNumber) =>
        parliamentNumber === LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
    )
    ? LEGISLATIVE_ASSEMBLY_PERSON_TITLE_SUFFIX
    : PERSON_TITLE_SUFFIX
}

export function formatParliamentOption(parliament: ParliamentData): string {
  if (parliament.parliament_number === LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER)
    return formatParliament(parliament.parliament_number)
  const firstYear = parseISO(parliament.first_sitting_date).getFullYear()
  const lastYear = parseISO(parliament.last_sitting_date).getFullYear()
  const years =
    firstYear === lastYear
      ? firstYear
      : `${firstYear}${RANGE_SEPARATOR}${lastYear}`
  return `${formatParliament(parliament.parliament_number)} (${years})`
}

export function formatLegislativeAssembly(
  legislativeAssembly: LegislativeAssemblyData
): string {
  const firstYear = parseISO(
    legislativeAssembly.first_sitting_date
  ).getFullYear()
  const lastYear = parseISO(legislativeAssembly.last_sitting_date).getFullYear()
  const years =
    firstYear === lastYear
      ? firstYear
      : `${firstYear}${RANGE_SEPARATOR}${lastYear}`
  return `${LEGISLATIVE_ASSEMBLY_LABEL} (${years})`
}

export function formatMembershipParliament(
  membership: {
    parliament_number: number
    legislative_assembly_election_year: number | null
  },
  legislativeAssemblies: LegislativeAssemblyData[]
): string {
  if (membership.legislative_assembly_election_year === null) {
    return formatParliament(membership.parliament_number)
  }
  const legislativeAssembly = findLegislativeAssembly(
    legislativeAssemblies,
    membership.legislative_assembly_election_year
  )
  return legislativeAssembly === undefined
    ? formatParliament(LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER)
    : formatLegislativeAssembly(legislativeAssembly)
}

export function formatParliamentRange(parliamentNumbers: number[]): string {
  const first = formatParliament(Math.min(...parliamentNumbers))
  const last = formatParliament(Math.max(...parliamentNumbers))
  return first === last ? first : `${first}${RANGE_SEPARATOR}${last}`
}

export function formatMembershipParliaments(
  memberships: MembershipData[]
): string {
  return formatParliamentRange(
    memberships.map((membership) => membership.parliament_number)
  )
}

function groupParliamentRuns(parliamentNumbers: number[]): number[][] {
  const runs: number[][] = []
  for (const parliamentNumber of [...new Set(parliamentNumbers)].sort(
    (a, b) => a - b
  )) {
    const lastRun = runs[runs.length - 1]
    if (lastRun?.[lastRun.length - 1] === parliamentNumber - 1) {
      lastRun.push(parliamentNumber)
    } else {
      runs.push([parliamentNumber])
    }
  }
  return runs
}

function isNumberRange(run: number[]): boolean {
  return run.length > 1 && run[0] !== LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
}

function formatParliamentRun(
  run: number[],
  isAfterNumberRange: boolean
): string {
  const first = run[0]
  const last = run[run.length - 1]
  if (first === last) return formatParliament(first)
  if (first === LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER) {
    return `${LEGISLATIVE_ASSEMBLY_LABEL}${RANGE_SEPARATOR}${formatParliament(last)}`
  }
  return isAfterNumberRange
    ? `${first}${RANGE_SEPARATOR}${last}`
    : `Parliaments ${first}${RANGE_SEPARATOR}${last}`
}

export function formatParliamentRuns(parliamentNumbers: number[]): string {
  return groupParliamentRuns(parliamentNumbers)
    .map((run, index, runs) =>
      formatParliamentRun(run, index > 0 && isNumberRange(runs[index - 1]))
    )
    .join(MEMBERSHIP_LIST_SEPARATOR)
}

export function formatMembershipSeats(membership: {
  party: string
  constituencies: string[]
}): string {
  return membership.constituencies
    .filter((constituency) => !membership.party.includes(constituency))
    .join(MEMBERSHIP_LIST_SEPARATOR)
}

export function getMembershipParties(memberships: MembershipData[]): string[] {
  return [
    ...new Set(
      memberships
        .map((membership) => membership.party)
        .filter((party) => party !== '')
    ),
  ]
}

export function formatMembershipSummary(memberships: MembershipData[]): string {
  if (memberships.length === 0) return ''
  return [
    formatMembershipParliaments(memberships),
    ...getMembershipParties(memberships),
  ].join(MEMBERSHIP_LIST_SEPARATOR)
}

function formatDateToPrecision(
  isoDate: string,
  precision: DatePrecision
): string {
  return precision === DatePrecision.DAY
    ? formatSittingDate(isoDate)
    : formatMonthYear(isoDate)
}

export function formatPartyAffiliationStart(
  partyAffiliation: PartyAffiliationData
): string {
  const startedOn = formatDateToPrecision(
    partyAffiliation.started_on,
    partyAffiliation.started_on_precision
  )
  return partyAffiliation.is_started_on_upper_bound
    ? `By ${startedOn}`
    : startedOn
}

function formatSeatEventDay({
  date,
  datePrecision = DatePrecision.DAY,
}: SeatEvent): string {
  return formatDateToPrecision(date, datePrecision)
}

export function formatSeatEventDate(seatEvent: SeatEvent): string {
  const printedDate = formatSeatEventDay(seatEvent)
  return seatEvent.isDateUpperBound ? `By ${printedDate}` : printedDate
}

export function formatSeatEventPeriodDate(seatEvent: SeatEvent): string {
  const printedDate = formatSeatEventDay(seatEvent)
  return seatEvent.isDateUpperBound
    ? `${printedDate} at the latest`
    : printedDate
}

export function formatSourceUrlHost(sourceUrl: string): string {
  return new URL(sourceUrl).hostname.replace(WWW_PREFIX, '')
}

export function getNameListSeparator(index: number, count: number): string {
  if (index === 0) return ''
  if (index === count - 1) {
    return count >= OXFORD_COMMA_NAME_COUNT
      ? NAME_LIST_OXFORD_LAST_SEPARATOR
      : NAME_LIST_LAST_SEPARATOR
  }
  return NAME_LIST_SEPARATOR
}
