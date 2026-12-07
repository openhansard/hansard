import type { LegislativeAssemblyData } from '@/api/parliaments/getAllParliaments'

function buildLegislativeAssembly(
  electionYear: number,
  pollingDay: string,
  firstSittingDate: string,
  lastSittingDate: string
): LegislativeAssemblyData {
  return {
    election_year: electionYear,
    polling_day: pollingDay,
    first_sitting_date: firstSittingDate,
    last_sitting_date: lastSittingDate,
    sitting_count: 0,
    report_count: 0,
    text_report_count: 0,
  }
}

export const LEGISLATIVE_ASSEMBLY_1955 = buildLegislativeAssembly(
  1955,
  '1955-04-02',
  '1955-04-22',
  '1959-03-19'
)

export const LEGISLATIVE_ASSEMBLY_1959 = buildLegislativeAssembly(
  1959,
  '1959-05-30',
  '1959-07-01',
  '1963-08-01'
)

export const LEGISLATIVE_ASSEMBLY_1963 = buildLegislativeAssembly(
  1963,
  '1963-09-21',
  '1963-10-22',
  '1965-06-16'
)

export const LEGISLATIVE_ASSEMBLIES = [
  LEGISLATIVE_ASSEMBLY_1955,
  LEGISLATIVE_ASSEMBLY_1959,
  LEGISLATIVE_ASSEMBLY_1963,
]
