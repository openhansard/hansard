import type { SittingData } from '@/api/sittings/getAllSittings'
import { parseISO } from 'date-fns'

export interface SittingRun {
  parliamentNumber: number
  legislativeAssemblyElectionYear: number | null
  hasParliamentLabel: boolean
  sittings: SittingData[]
}

export interface SittingYear {
  year: number
  runs: SittingRun[]
}

export function getSittingYear(sittingDate: string): number {
  return parseISO(sittingDate).getFullYear()
}

function isSameParliamentOrTerm(
  sitting: SittingData,
  run: Pick<SittingRun, 'parliamentNumber' | 'legislativeAssemblyElectionYear'>
): boolean {
  return (
    run.parliamentNumber === sitting.parliament_number &&
    run.legislativeAssemblyElectionYear ===
      sitting.legislative_assembly_election_year
  )
}

// A run holds one Parliament's or one Assembly term's sittings in one year.
// Its label shows where the Parliament or term changes in the list as read
// from the top, so a year inside one Parliament or term carries none.
export function groupSittingsByYear(sittings: SittingData[]): SittingYear[] {
  const sittingYears: SittingYear[] = []
  let lastLabelledRun: SittingRun | undefined
  for (const sitting of sittings) {
    const year = getSittingYear(sitting.sitting_date)
    let sittingYear = sittingYears[sittingYears.length - 1]
    if (sittingYear?.year !== year) {
      sittingYear = { year, runs: [] }
      sittingYears.push(sittingYear)
    }
    const lastRun = sittingYear.runs[sittingYear.runs.length - 1]
    if (lastRun !== undefined && isSameParliamentOrTerm(sitting, lastRun)) {
      lastRun.sittings.push(sitting)
    } else {
      const run: SittingRun = {
        parliamentNumber: sitting.parliament_number,
        legislativeAssemblyElectionYear:
          sitting.legislative_assembly_election_year,
        hasParliamentLabel:
          lastLabelledRun === undefined ||
          !isSameParliamentOrTerm(sitting, lastLabelledRun),
        sittings: [sitting],
      }
      sittingYear.runs.push(run)
      lastLabelledRun = run
    }
  }
  return sittingYears
}

export function pickActiveYear(
  years: number[],
  visibleYears: number[],
  hash: string
): number {
  const linkedYear = years.find((year) => String(year) === hash)
  if (linkedYear !== undefined && visibleYears.includes(linkedYear)) {
    return linkedYear
  }
  return years.find((year) => visibleYears.includes(year)) ?? years[0]
}
