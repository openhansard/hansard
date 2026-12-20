import type {
  LegislativeAssemblyData,
  ParliamentData,
} from '@/api/parliaments/getAllParliaments'
import type { MembershipData } from '@/api/people/getAllPersons'
import {
  LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
  RANGE_SEPARATOR,
} from '@/constants/constants'
import {
  LATEST_MEMBERSHIP_PARLIAMENT_NUMBER,
  ONGOING_YEARS_PREFIX,
} from '@/constants/people/constants'
import { getMembershipListKey } from '@/lib/utils'
import { parseISO } from 'date-fns'

export interface LegislatureTerm {
  key: string
  first_sitting_date: string
  last_sitting_date: string
}

export interface MembershipSeatRun {
  key: string
  constituencies: string[]
  party: string
  years: string
}

function getLegislativeAssemblyTermKey(electionYear: number): string {
  return `assembly-${electionYear}`
}

function getParliamentTermKey(parliamentNumber: number): string {
  return `parliament-${parliamentNumber}`
}

function getMembershipTermKey(membership: MembershipData): string {
  return membership.legislative_assembly_election_year === null
    ? getParliamentTermKey(membership.parliament_number)
    : getLegislativeAssemblyTermKey(
        membership.legislative_assembly_election_year
      )
}

export function listLegislatureTerms(
  parliaments: ParliamentData[],
  legislativeAssemblies: LegislativeAssemblyData[]
): LegislatureTerm[] {
  const assemblyTerms = [...legislativeAssemblies]
    .sort((a, b) => a.election_year - b.election_year)
    .map((legislativeAssembly) => ({
      key: getLegislativeAssemblyTermKey(legislativeAssembly.election_year),
      first_sitting_date: legislativeAssembly.first_sitting_date,
      last_sitting_date: legislativeAssembly.last_sitting_date,
    }))
  const parliamentTerms = parliaments
    .filter(
      (parliament) =>
        parliament.parliament_number !== LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
    )
    .sort((a, b) => a.parliament_number - b.parliament_number)
    .map((parliament) => ({
      key: getParliamentTermKey(parliament.parliament_number),
      first_sitting_date: parliament.first_sitting_date,
      last_sitting_date: parliament.last_sitting_date,
    }))
  return [...assemblyTerms, ...parliamentTerms]
}

function isSameSeat(previous: MembershipData, next: MembershipData): boolean {
  if (previous.is_member !== next.is_member) return false
  if (previous.constituencies.length !== next.constituencies.length)
    return false
  if (previous.constituencies.length === 0) return previous.party === next.party
  return previous.constituencies.every(
    (constituency, index) => constituency === next.constituencies[index]
  )
}

function isNextTerm(
  termKeys: string[],
  previous: MembershipData,
  next: MembershipData
): boolean {
  const previousIndex = termKeys.indexOf(getMembershipTermKey(previous))
  return (
    previousIndex !== -1 &&
    termKeys.indexOf(getMembershipTermKey(next)) === previousIndex + 1
  )
}

function getYear(date: string): number {
  return parseISO(date).getFullYear()
}

// A President's membership has no sittings of its own, so its years are the
// term's. The term of the latest Parliament has not ended.
function formatSeatRunYears(
  terms: LegislatureTerm[],
  first: MembershipData,
  last: MembershipData
): string {
  const firstTerm = terms.find(
    (term) => term.key === getMembershipTermKey(first)
  )
  const lastTerm = terms.find((term) => term.key === getMembershipTermKey(last))
  const firstDate = first.first_sitting_date ?? firstTerm?.first_sitting_date
  const lastDate = last.last_sitting_date ?? lastTerm?.last_sitting_date
  if (firstDate === undefined || lastDate === undefined) return ''
  const firstYear = getYear(firstDate)
  const isOngoing =
    last.is_sitting ||
    (last.last_sitting_date === null &&
      getMembershipTermKey(last) ===
        getParliamentTermKey(LATEST_MEMBERSHIP_PARLIAMENT_NUMBER))
  if (isOngoing) return `${ONGOING_YEARS_PREFIX}${firstYear}`
  const lastYear = getYear(lastDate)
  return firstYear === lastYear
    ? String(firstYear)
    : `${firstYear}${RANGE_SEPARATOR}${lastYear}`
}

export function getMembershipSeatRuns(
  memberships: MembershipData[],
  terms: LegislatureTerm[]
): MembershipSeatRun[] {
  const termKeys = terms.map((term) => term.key)
  const runs: MembershipData[][] = []
  for (const membership of memberships) {
    const lastRun = runs[runs.length - 1]
    const lastMembership = lastRun?.[lastRun.length - 1]
    if (
      lastMembership !== undefined &&
      isSameSeat(lastMembership, membership) &&
      isNextTerm(termKeys, lastMembership, membership)
    ) {
      lastRun.push(membership)
    } else {
      runs.push([membership])
    }
  }
  return runs.map((run) => {
    const first = run[0]
    const last = run[run.length - 1]
    return {
      key: getMembershipListKey(first),
      constituencies: first.constituencies,
      party: first.party,
      years: formatSeatRunYears(terms, first, last),
    }
  })
}
