import type { SittingData } from '@/api/sittings/getAllSittings'
import { parseISO } from 'date-fns'

export interface SittingRun {
  parliamentNumber: number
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

// A run holds one Parliament's sittings in one year. Its Parliament label
// shows where the Parliament changes in the list as read from the top, so a
// year inside one Parliament carries none.
export function groupSittingsByYear(sittings: SittingData[]): SittingYear[] {
  const sittingYears: SittingYear[] = []
  let lastParliamentNumber: number | undefined
  for (const sitting of sittings) {
    const year = getSittingYear(sitting.sitting_date)
    let sittingYear = sittingYears[sittingYears.length - 1]
    if (sittingYear?.year !== year) {
      sittingYear = { year, runs: [] }
      sittingYears.push(sittingYear)
    }
    const lastRun = sittingYear.runs[sittingYear.runs.length - 1]
    if (lastRun?.parliamentNumber === sitting.parliament_number) {
      lastRun.sittings.push(sitting)
    } else {
      sittingYear.runs.push({
        parliamentNumber: sitting.parliament_number,
        hasParliamentLabel: sitting.parliament_number !== lastParliamentNumber,
        sittings: [sitting],
      })
      lastParliamentNumber = sitting.parliament_number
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
