import type {
  GetMinistryResponse,
  MinistryPageHolderData,
} from '@/api/offices/getMinistry'
import type { PrintedRangeData } from '@/api/offices/getOffices'

function getRanges(holder: MinistryPageHolderData): PrintedRangeData[] {
  return holder.memberships.flatMap((membership) => membership.ranges)
}

// Someone who holds a role now keeps every spell in that role, and loses the
// roles they held here before it.
function getHolderInCurrentRoles(
  holder: MinistryPageHolderData,
  lastSittingDate: string
): MinistryPageHolderData {
  const currentRoles = new Set(
    getRanges(holder)
      .filter((range) => range.last_print.sitting_date === lastSittingDate)
      .flatMap((range) => range.lanes)
      .map((lane) => lane.role)
  )
  const memberships = holder.memberships
    .map((membership) => ({
      ...membership,
      ranges: membership.ranges
        .map((range) => ({
          ...range,
          lanes: range.lanes.filter((lane) => currentRoles.has(lane.role)),
        }))
        .filter((range) => range.lanes.length > 0),
    }))
    .filter((membership) => membership.ranges.length > 0)
  return { ...holder, memberships }
}

export function getFirstPrintDate(holders: MinistryPageHolderData[]): string {
  return holders
    .flatMap(getRanges)
    .map((range) => range.first_print.sitting_date)
    .sort()[0]
}

export function getMinistryWithCurrentHolders(
  ministry: GetMinistryResponse
): GetMinistryResponse {
  if (ministry.holders.length === 0) return ministry
  const lastPrintDates = ministry.holders
    .flatMap(getRanges)
    .map((range) => range.last_print.sitting_date)
    .sort()
  const lastSittingDate = lastPrintDates[lastPrintDates.length - 1]
  const holders = ministry.holders
    .map((holder) => getHolderInCurrentRoles(holder, lastSittingDate))
    .filter((holder) => holder.memberships.length > 0)
  const firstPrintDate = getFirstPrintDate(holders)
  return {
    ...ministry,
    holders,
    names: ministry.names.filter(
      (name) => name.last_sitting_date >= firstPrintDate
    ),
  }
}
