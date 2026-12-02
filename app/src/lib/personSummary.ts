import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import type { PersonMembershipData } from '@/api/people/getPerson'
import type { PersonPrintedRangesMembershipData } from '@/api/people/getPersonPrintedRanges'
import { isSittingMember } from '@/lib/utils'

const OFFICE_SEPARATOR = '; '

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
  const offices = officeMemberships
    .flatMap((membership) => membership.ranges)
    .filter((range) => range.last_print.sitting_date === latestSittingDate)
    .map((range) => range.office_printed)
  return [...new Set(offices)].join(OFFICE_SEPARATOR)
}
