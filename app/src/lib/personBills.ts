import type { LegislativeAssemblyData } from '@/api/parliaments/getAllParliaments'
import type { PersonBillData } from '@/api/people/getPersonBills'
import { LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER } from '@/constants/constants'
import { findLegislativeAssemblyByDate } from '@/lib/legislativeAssemblies'
import type { MemberTimelineBill } from '@/lib/memberTimeline'
import { getOfficeChartColumnKey } from '@/lib/officeChart'

export interface PersonBillGroup {
  parliamentNumber: number
  legislativeAssemblyElectionYear: number | null
  bills: MemberTimelineBill[]
}

function compareByFirstReportNewestFirst(
  first: MemberTimelineBill,
  second: MemberTimelineBill
): number {
  return (
    second.firstReport.sitting_date.localeCompare(
      first.firstReport.sitting_date
    ) || second.bill.bill_key.localeCompare(first.bill.bill_key)
  )
}

export function groupPersonBillsByParliament(
  bills: PersonBillData[],
  legislativeAssemblies: LegislativeAssemblyData[]
): PersonBillGroup[] {
  const columnKeyToGroup = new Map<string, PersonBillGroup>()
  for (const bill of bills) {
    const firstReport = bill.reports[0]
    const legislativeAssemblyElectionYear =
      firstReport.parliament_number === LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
        ? (findLegislativeAssemblyByDate(
            legislativeAssemblies,
            firstReport.sitting_date
          )?.election_year ?? null)
        : null
    const columnKey = getOfficeChartColumnKey(
      firstReport.parliament_number,
      legislativeAssemblyElectionYear
    )
    const group = columnKeyToGroup.get(columnKey) ?? {
      parliamentNumber: firstReport.parliament_number,
      legislativeAssemblyElectionYear,
      bills: [],
    }
    group.bills.push({ bill, firstReport })
    columnKeyToGroup.set(columnKey, group)
  }
  return [...columnKeyToGroup.values()]
    .sort(
      (first, second) =>
        second.parliamentNumber - first.parliamentNumber ||
        (second.legislativeAssemblyElectionYear ?? 0) -
          (first.legislativeAssemblyElectionYear ?? 0)
    )
    .map((group) => ({
      ...group,
      bills: group.bills.sort(compareByFirstReportNewestFirst),
    }))
}

export function countPersonBillsByParliament(
  groups: PersonBillGroup[]
): Map<string, number> {
  return new Map(
    groups.map((group) => [
      getOfficeChartColumnKey(
        group.parliamentNumber,
        group.legislativeAssemblyElectionYear
      ),
      group.bills.length,
    ])
  )
}

export function countPersonBills(groups: PersonBillGroup[]): number {
  return groups.reduce((sum, group) => sum + group.bills.length, 0)
}

export function getPersonBillsAnchorId(
  parliamentNumber: number,
  legislativeAssemblyElectionYear: number | null
): string {
  return legislativeAssemblyElectionYear === null
    ? `bills-parliament-${parliamentNumber}`
    : `bills-parliament-${parliamentNumber}-a${legislativeAssemblyElectionYear}`
}
