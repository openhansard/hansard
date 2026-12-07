import type {
  LegislativeAssemblyData,
  ParliamentData,
} from '@/api/parliaments/getAllParliaments'
import type { PersonMembershipData } from '@/api/people/getPerson'
import type { PersonPrintedRangesMembershipData } from '@/api/people/getPersonPrintedRanges'
import { LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER } from '@/constants/constants'
import { findLegislativeAssemblyByDate } from '@/lib/legislativeAssemblies'
import { isSittingMember } from '@/lib/utils'

const OFFICE_SEPARATOR = '; '

const SEAT_SEPARATOR = ', '

export function getMembershipInParliament(
  memberships: PersonMembershipData[],
  parliamentNumber: number,
  sittingDate: string,
  legislativeAssemblies: LegislativeAssemblyData[]
): PersonMembershipData | undefined {
  if (parliamentNumber !== LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER) {
    return memberships.find(
      (membership) => membership.parliament_number === parliamentNumber
    )
  }
  const electionYear = findLegislativeAssemblyByDate(
    legislativeAssemblies,
    sittingDate
  )?.election_year
  const assemblyMemberships = memberships.filter(
    (membership) =>
      (membership.parliament_number ===
        LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER ||
        membership.is_legislative_assembly) &&
      (electionYear === undefined ||
        membership.legislative_assembly_election_year === electionYear)
  )
  return (
    assemblyMemberships.find((membership) => membership.is_member) ??
    assemblyMemberships[0]
  )
}

export function formatSeatAtSitting(
  membership: PersonMembershipData | undefined,
  printedSeat: string | null
): string {
  if (printedSeat !== null) return printedSeat
  return membership?.constituencies.join(SEAT_SEPARATOR) ?? ''
}

export function formatPrintedOfficeAtSitting(
  officeMemberships: PersonPrintedRangesMembershipData[],
  sittingDate: string
): string {
  const offices = officeMemberships
    .flatMap((membership) => membership.ranges)
    .filter(
      (range) =>
        range.first_print.sitting_date <= sittingDate &&
        range.last_print.sitting_date >= sittingDate
    )
    .map((range) => range.office_printed)
  return [...new Set(offices)].join(OFFICE_SEPARATOR)
}

export function formatLatestPrintedOffice(
  memberships: PersonMembershipData[],
  officeMemberships: PersonPrintedRangesMembershipData[],
  parliaments: ParliamentData[]
): string {
  if (!isSittingMember(memberships)) return ''
  const lastSittingDates = parliaments
    .map((parliament) => parliament.last_sitting_date)
    .sort()
  const latestSittingDate = lastSittingDates[lastSittingDates.length - 1]
  return formatPrintedOfficeAtSitting(officeMemberships, latestSittingDate)
}
