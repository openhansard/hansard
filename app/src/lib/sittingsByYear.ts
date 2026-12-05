import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import type { SittingData } from '@/api/sittings/getAllSittings'
import type { SittingRun } from '@/lib/sittingYears'
import { getSittingYear } from '@/lib/sittingYears'
import { sortBySittingDateOldestFirst } from '@/lib/utils'

export interface YearLink {
  year: number
  hash: string
}

export interface ParliamentYearLinks {
  parliamentNumber: number
  yearLinks: YearLink[]
}

const RUN_ANCHOR_ID = /^\d+-p\d+$/

export function getRunAnchorId(year: number, parliamentNumber: number): string {
  return `${year}-p${parliamentNumber}`
}

export function isRunAnchorId(hash: string): boolean {
  return RUN_ANCHOR_ID.test(hash)
}

export function getParliamentYearLinks(
  parliaments: ParliamentData[]
): ParliamentYearLinks[] {
  const newestFirst = [...parliaments].sort(
    (a, b) => b.parliament_number - a.parliament_number
  )
  const linkedYears = new Set<number>()
  return newestFirst.map((parliament) => {
    const lastYear = getSittingYear(parliament.last_sitting_date)
    const firstYear = getSittingYear(parliament.first_sitting_date)
    const yearLinks: YearLink[] = []
    for (let year = lastYear; year >= firstYear; year--) {
      yearLinks.push({
        year,
        hash: linkedYears.has(year)
          ? getRunAnchorId(year, parliament.parliament_number)
          : String(year),
      })
    }
    for (const { year } of yearLinks) linkedYears.add(year)
    return { parliamentNumber: parliament.parliament_number, yearLinks }
  })
}

export function getSittingYearsNewestFirst(
  parliamentYearLinks: ParliamentYearLinks[]
): number[] {
  const years = parliamentYearLinks.flatMap(({ yearLinks }) =>
    yearLinks.map(({ year }) => year)
  )
  return [...new Set(years)].sort((a, b) => b - a)
}

// A copied heading link keeps the year the list started at, such as
// ?year=2026#2025. Starting at the linked year puts its heading on the first
// page, so the page does not jump there when a later page loads it.
export function pickStartYear(
  requestedYear: number | undefined,
  hash: string,
  years: number[]
): number | undefined {
  const linkedYear = Number.parseInt(hash, 10)
  if (years.includes(linkedYear)) return linkedYear
  if (requestedYear !== undefined && years.includes(requestedYear)) {
    return requestedYear
  }
  return years[0]
}

// The list by Parliament this page replaced linked /sittings?parliament=13,
// and a sitting's breadcrumb links /sittings?parliament=13#2020. Such a link
// opens on that Parliament's run in the year it names, or in its last year.
export function pickParliamentYearLink(
  parliamentYearLinks: ParliamentYearLinks[],
  parliamentNumber: number,
  hash: string
): YearLink | undefined {
  const yearLinks =
    parliamentYearLinks.find(
      (parliament) => parliament.parliamentNumber === parliamentNumber
    )?.yearLinks ?? []
  const linkedYear = Number.parseInt(hash, 10)
  return yearLinks.find(({ year }) => year === linkedYear) ?? yearLinks[0]
}

export function sortSittingsNewestFirst(
  sittings: SittingData[]
): SittingData[] {
  return sortBySittingDateOldestFirst(sittings).reverse()
}

// Each run is one Parliament, so a run after a year's first is an older
// Parliament, and its label takes the anchor a year link can name.
export function getRunAnchorIds(
  year: number,
  runs: SittingRun[]
): (string | undefined)[] {
  return runs.map((run, index) =>
    index === 0 ? undefined : getRunAnchorId(year, run.parliamentNumber)
  )
}

export function groupYearsByDecade(yearsNewestFirst: number[]): number[][] {
  const decades: number[][] = []
  for (const year of yearsNewestFirst) {
    const decade = decades[decades.length - 1]
    if (
      decade !== undefined &&
      Math.floor(decade[0] / 10) === Math.floor(year / 10)
    ) {
      decade.push(year)
    } else {
      decades.push([year])
    }
  }
  return decades
}
