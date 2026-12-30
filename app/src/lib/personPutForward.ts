import type { LegislativeAssemblyData } from '@/api/parliaments/getAllParliaments'
import type {
  PersonPutForwardData,
  PutForwardResultData,
} from '@/api/people/getPersonPutForward'
import {
  LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
  RANGE_SEPARATOR,
} from '@/constants/constants'
import { PUT_FORWARD_GROUP_ORDER } from '@/constants/putForward/constants'
import {
  PutForwardGroup,
  PutForwardKind,
  PutForwardRole,
} from '@/constants/putForward/enums'
import { formatSittingDate } from '@/lib/format'
import { findLegislativeAssemblyByDate } from '@/lib/legislativeAssemblies'
import { getOfficeChartColumnKey } from '@/lib/officeChart'

export interface PutForwardRun {
  group: PutForwardGroup
  rows: PersonPutForwardData[]
}

export interface PutForwardParliamentGroup {
  parliamentNumber: number
  legislativeAssemblyElectionYear: number | null
  runs: PutForwardRun[]
}

export function getPutForwardGroup(
  row: PersonPutForwardData
): PutForwardGroup | null {
  if (!Object.values(PutForwardKind).includes(row.kind)) return null
  if (row.kind === PutForwardKind.AMENDMENT) return PutForwardGroup.AMENDMENT
  if (row.role === PutForwardRole.STAND_IN) {
    return row.kind === PutForwardKind.BILL
      ? PutForwardGroup.STAND_IN_BILL
      : PutForwardGroup.STAND_IN_MOTION
  }
  if (row.role === PutForwardRole.ALSO_NAMED) {
    return row.kind === PutForwardKind.BILL
      ? PutForwardGroup.NAMED_BILL
      : PutForwardGroup.NAMED_MOTION
  }
  if (row.kind === PutForwardKind.BILL) return PutForwardGroup.BILL
  if (row.kind === PutForwardKind.MOTION) return PutForwardGroup.MOTION
  if (row.kind === PutForwardKind.ADJOURNMENT_MATTER) {
    return PutForwardGroup.ADJOURNMENT_MATTER
  }
  if (row.kind === PutForwardKind.LEAVE_MOTION) {
    return PutForwardGroup.LEAVE_MOTION
  }
  return PutForwardGroup.PETITION
}

function getRuns(rows: PersonPutForwardData[]): PutForwardRun[] {
  return PUT_FORWARD_GROUP_ORDER.map((group) => ({
    group,
    rows: rows.filter((row) => getPutForwardGroup(row) === group),
  })).filter((run) => run.rows.length > 0)
}

export function groupPutForwardByParliament(
  rows: PersonPutForwardData[],
  legislativeAssemblies: LegislativeAssemblyData[]
): PutForwardParliamentGroup[] {
  const columnKeyToRows = new Map<
    string,
    Omit<PutForwardParliamentGroup, 'runs'> & { rows: PersonPutForwardData[] }
  >()
  for (const row of rows) {
    const legislativeAssemblyElectionYear =
      row.parliament_number === LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
        ? (findLegislativeAssemblyByDate(
            legislativeAssemblies,
            row.sitting_date
          )?.election_year ?? null)
        : null
    const columnKey = getOfficeChartColumnKey(
      row.parliament_number,
      legislativeAssemblyElectionYear
    )
    const group = columnKeyToRows.get(columnKey) ?? {
      parliamentNumber: row.parliament_number,
      legislativeAssemblyElectionYear,
      rows: [],
    }
    group.rows.push(row)
    columnKeyToRows.set(columnKey, group)
  }
  return [...columnKeyToRows.values()]
    .sort(
      (first, second) =>
        second.parliamentNumber - first.parliamentNumber ||
        (second.legislativeAssemblyElectionYear ?? 0) -
          (first.legislativeAssemblyElectionYear ?? 0)
    )
    .map(({ rows: groupRows, ...group }) => ({
      ...group,
      runs: getRuns(groupRows),
    }))
    .filter((group) => group.runs.length > 0)
}

export function getPutForwardAnchorId(
  parliamentNumber: number,
  legislativeAssemblyElectionYear: number | null
): string {
  return legislativeAssemblyElectionYear === null
    ? `put-forward-parliament-${parliamentNumber}`
    : `put-forward-parliament-${parliamentNumber}-a${legislativeAssemblyElectionYear}`
}

// A browser can reuse an API answer for an hour, so the first hour after these
// fields ship can pair the new code with an answer that lacks them.
export function getPutForwardResults(
  row: PersonPutForwardData
): PutForwardResultData[] {
  return row.results ?? []
}

export function formatPutForwardDate(row: PersonPutForwardData): string {
  const lastSittingDate = row.last_sitting_date ?? null
  return lastSittingDate === null
    ? formatSittingDate(row.sitting_date)
    : `${formatSittingDate(row.sitting_date)}${RANGE_SEPARATOR}${formatSittingDate(lastSittingDate)}`
}
