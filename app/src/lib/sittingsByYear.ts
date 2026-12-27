import type {
  LegislativeAssemblyData,
  ParliamentData,
} from '@/api/parliaments/getAllParliaments'
import type { SittingData } from '@/api/sittings/getAllSittings'
import { LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER } from '@/constants/constants'
import type { SittingRun } from '@/lib/sittingYears'
import { getSittingYear } from '@/lib/sittingYears'
import { sortBySittingDateOldestFirst } from '@/lib/utils'
import { linkOptions } from '@tanstack/react-router'

export interface YearLink {
  year: number
  hash: string
}

export interface ParliamentYearLinks {
  parliamentNumber: number
  legislativeAssemblyElectionYear: number | null
  yearLinks: YearLink[]
}

const RUN_ANCHOR_ID = /^\d+-(p\d+|a\d{4})$/

export function getRunAnchorId(
  year: number,
  parliamentNumber: number,
  legislativeAssemblyElectionYear: number | null
): string {
  return legislativeAssemblyElectionYear === null
    ? `${year}-p${parliamentNumber}`
    : `${year}-a${legislativeAssemblyElectionYear}`
}

export interface SittingsLinkTarget {
  parliamentNumber: number
  legislativeAssemblyElectionYear: number | null
  year: number
}

// The Sittings step of a sitting's or a report's breadcrumb opens the
// sitting's Parliament or Assembly term and year.
export function buildSittingsLink({
  parliamentNumber,
  legislativeAssemblyElectionYear,
  year,
}: SittingsLinkTarget) {
  return legislativeAssemblyElectionYear === null
    ? linkOptions({
        to: '/sittings',
        search: { parliament: parliamentNumber },
        hash: String(year),
      })
    : linkOptions({
        to: '/sittings',
        search: { assembly: legislativeAssemblyElectionYear },
        hash: getRunAnchorId(
          year,
          parliamentNumber,
          legislativeAssemblyElectionYear
        ),
      })
}

export function isRunAnchorId(hash: string): boolean {
  return RUN_ANCHOR_ID.test(hash)
}

interface YearLinkSource {
  parliamentNumber: number
  legislativeAssemblyElectionYear: number | null
  firstSittingDate: string
  lastSittingDate: string
}

function getYearLinkSourcesNewestFirst(
  parliaments: ParliamentData[],
  legislativeAssemblies: LegislativeAssemblyData[]
): YearLinkSource[] {
  const parliamentSources = [...parliaments]
    .filter(
      ({ parliament_number }) =>
        legislativeAssemblies.length === 0 ||
        parliament_number !== LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
    )
    .sort((a, b) => b.parliament_number - a.parliament_number)
    .map((parliament) => ({
      parliamentNumber: parliament.parliament_number,
      legislativeAssemblyElectionYear: null,
      firstSittingDate: parliament.first_sitting_date,
      lastSittingDate: parliament.last_sitting_date,
    }))
  const legislativeAssemblySources = [...legislativeAssemblies]
    .sort((a, b) => b.election_year - a.election_year)
    .map((legislativeAssembly) => ({
      parliamentNumber: LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
      legislativeAssemblyElectionYear: legislativeAssembly.election_year,
      firstSittingDate: legislativeAssembly.first_sitting_date,
      lastSittingDate: legislativeAssembly.last_sitting_date,
    }))
  return [...parliamentSources, ...legislativeAssemblySources]
}

export function getParliamentYearLinks(
  parliaments: ParliamentData[],
  legislativeAssemblies: LegislativeAssemblyData[]
): ParliamentYearLinks[] {
  const linkedYears = new Set<number>()
  return getYearLinkSourcesNewestFirst(parliaments, legislativeAssemblies).map(
    (source) => {
      const lastYear = getSittingYear(source.lastSittingDate)
      const firstYear = getSittingYear(source.firstSittingDate)
      const yearLinks: YearLink[] = []
      for (let year = lastYear; year >= firstYear; year--) {
        yearLinks.push({
          year,
          hash: linkedYears.has(year)
            ? getRunAnchorId(
                year,
                source.parliamentNumber,
                source.legislativeAssemblyElectionYear
              )
            : String(year),
        })
      }
      for (const { year } of yearLinks) linkedYears.add(year)
      return {
        parliamentNumber: source.parliamentNumber,
        legislativeAssemblyElectionYear: source.legislativeAssemblyElectionYear,
        yearLinks,
      }
    }
  )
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

function pickYearLink(
  yearLinks: YearLink[],
  hash: string
): YearLink | undefined {
  const linkedYear = Number.parseInt(hash, 10)
  return yearLinks.find(({ year }) => year === linkedYear) ?? yearLinks[0]
}

// The list by Parliament this page replaced linked /sittings?parliament=13,
// and a sitting's breadcrumb links /sittings?parliament=13#2020. Such a link
// opens on that Parliament's run in the year it names, or in its last year.
// An old /sittings?parliament=0 link picks from every Assembly term, newest
// first.
export function pickParliamentYearLink(
  parliamentYearLinks: ParliamentYearLinks[],
  parliamentNumber: number,
  hash: string
): YearLink | undefined {
  const yearLinks = parliamentYearLinks
    .filter((parliament) => parliament.parliamentNumber === parliamentNumber)
    .flatMap((parliament) => parliament.yearLinks)
  return pickYearLink(yearLinks, hash)
}

export function pickLegislativeAssemblyYearLink(
  parliamentYearLinks: ParliamentYearLinks[],
  electionYear: number,
  hash: string
): YearLink | undefined {
  const yearLinks =
    parliamentYearLinks.find(
      (parliament) =>
        parliament.legislativeAssemblyElectionYear === electionYear
    )?.yearLinks ?? []
  return pickYearLink(yearLinks, hash)
}

export function sortSittingsNewestFirst(
  sittings: SittingData[]
): SittingData[] {
  return sortBySittingDateOldestFirst(sittings).reverse()
}

// Each run is one Parliament or Assembly term, so a run after a year's first
// is an older one, and its label takes the anchor a year link can name.
export function getRunAnchorIds(
  year: number,
  runs: SittingRun[]
): (string | undefined)[] {
  return runs.map((run, index) =>
    index === 0
      ? undefined
      : getRunAnchorId(
          year,
          run.parliamentNumber,
          run.legislativeAssemblyElectionYear
        )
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
