import type {
  LegislativeAssemblyData,
  ParliamentData,
} from '@/api/parliaments/getAllParliaments'
import type { MembershipData } from '@/api/people/getAllPersons'
import {
  LEGISLATIVE_ASSEMBLY_1955,
  LEGISLATIVE_ASSEMBLY_1959,
} from '@/lib/__fixtures__/legislativeAssemblies'
import {
  getMembershipSeatRuns,
  listLegislatureTerms,
} from '@/lib/membershipSeatRuns'
import { describe, expect, it } from 'vitest'

function buildParliament(
  parliamentNumber: number,
  firstSittingDate: string,
  lastSittingDate: string
): ParliamentData {
  return {
    parliament_number: parliamentNumber,
    sitting_count: 1,
    report_count: 1,
    text_report_count: 1,
    first_sitting_date: firstSittingDate,
    last_sitting_date: lastSittingDate,
  }
}

const LEGISLATIVE_ASSEMBLIES: LegislativeAssemblyData[] = [
  LEGISLATIVE_ASSEMBLY_1959,
  LEGISLATIVE_ASSEMBLY_1955,
]

const PARLIAMENTS: ParliamentData[] = [
  buildParliament(0, '1955-04-22', '1965-06-16'),
  buildParliament(14, '2020-08-24', '2025-04-08'),
  buildParliament(13, '2016-01-15', '2020-06-05'),
  buildParliament(15, '2025-09-05', '2026-11-04'),
]

const TERMS = listLegislatureTerms(PARLIAMENTS, LEGISLATIVE_ASSEMBLIES)

function buildMembership(
  term: { parliament: number } | { assembly: number },
  constituencies: string[],
  dates: [string, string] | null,
  overrides: Partial<MembershipData> = {}
): MembershipData {
  const isAssembly = 'assembly' in term
  return {
    parliament_number: isAssembly ? 0 : term.parliament,
    legislative_assembly_election_year: isAssembly ? term.assembly : null,
    party: "People's Action Party",
    party_affiliations: [],
    is_legislative_assembly: isAssembly,
    is_member: true,
    is_sitting: false,
    constituencies,
    first_sitting_date: dates?.[0] ?? null,
    last_sitting_date: dates?.[1] ?? null,
    ...overrides,
  }
}

describe('listLegislatureTerms', () => {
  it('orders the Assemblies by election year before the Parliaments by number', () => {
    expect(TERMS.map((term) => term.key)).toEqual([
      'assembly-1955',
      'assembly-1959',
      'parliament-13',
      'parliament-14',
      'parliament-15',
    ])
  })
})

describe('getMembershipSeatRuns', () => {
  it('joins one seat held over following terms into one run, whatever the party', () => {
    const runs = getMembershipSeatRuns(
      [
        buildMembership(
          { parliament: 13 },
          ['Jurong'],
          ['2016-01-15', '2020-06-05']
        ),
        buildMembership(
          { parliament: 14 },
          ['Jurong'],
          ['2020-08-24', '2023-07-06'],
          { party: 'Independent' }
        ),
      ],
      TERMS
    )

    expect(runs).toHaveLength(1)
    expect(runs[0].constituencies).toEqual(['Jurong'])
    expect(runs[0].years).toBe('2016 to 2023')
  })

  it('takes the years from the sittings of the membership, not the term', () => {
    const [run] = getMembershipSeatRuns(
      [
        buildMembership(
          { assembly: 1955 },
          ['ex-officio'],
          ['1955-06-29', '1956-04-12']
        ),
      ],
      TERMS
    )

    expect(run.years).toBe('1955 to 1956')
  })

  it('starts a new run when the seat changes', () => {
    const runs = getMembershipSeatRuns(
      [
        buildMembership(
          { parliament: 14 },
          ['Nee Soon'],
          ['2020-08-24', '2025-04-08']
        ),
        buildMembership(
          { parliament: 15 },
          ['Marine Parade-Braddell Heights'],
          ['2025-09-05', '2026-07-07']
        ),
      ],
      TERMS
    )

    expect(runs.map((run) => [run.constituencies, run.years])).toEqual([
      [['Nee Soon'], '2020 to 2025'],
      [['Marine Parade-Braddell Heights'], '2025 to 2026'],
    ])
  })

  it('starts a new run when a term is missed', () => {
    const runs = getMembershipSeatRuns(
      [
        buildMembership(
          { parliament: 13 },
          ['Jurong'],
          ['2016-01-15', '2020-06-05']
        ),
        buildMembership(
          { parliament: 15 },
          ['Jurong'],
          ['2025-09-05', '2026-07-07']
        ),
      ],
      TERMS
    )

    expect(runs).toHaveLength(2)
  })

  it('joins an Assembly and the next one', () => {
    const runs = getMembershipSeatRuns(
      [
        buildMembership(
          { assembly: 1955 },
          ['Tanjong Pagar'],
          ['1955-04-22', '1959-03-19']
        ),
        buildMembership(
          { assembly: 1959 },
          ['Tanjong Pagar'],
          ['1959-07-01', '1963-08-01']
        ),
      ],
      TERMS
    )

    expect(runs).toHaveLength(1)
    expect(runs[0].years).toBe('1955 to 1963')
  })

  it('reads from the first year for a seat its member still holds', () => {
    const [run] = getMembershipSeatRuns(
      [
        buildMembership(
          { parliament: 15 },
          ['Sengkang'],
          ['2025-09-05', '2026-11-04'],
          { is_sitting: true }
        ),
      ],
      TERMS
    )

    expect(run.years).toBe('from 2025')
  })

  it('takes the term years for a membership with no sittings of its own', () => {
    const runs = getMembershipSeatRuns(
      [
        buildMembership({ parliament: 13 }, [], null, {
          party: 'Non-partisan',
          is_member: false,
        }),
        buildMembership({ parliament: 14 }, [], null, {
          party: 'Non-partisan',
          is_member: false,
        }),
      ],
      TERMS
    )

    expect(runs).toHaveLength(1)
    expect(runs[0].party).toBe('Non-partisan')
    expect(runs[0].years).toBe('2016 to 2025')
  })

  it('reads from the first year for a membership in the latest Parliament with no sittings of its own', () => {
    const [run] = getMembershipSeatRuns(
      [
        buildMembership({ parliament: 15 }, [], null, {
          party: 'Non-partisan',
          is_member: false,
        }),
      ],
      TERMS
    )

    expect(run.years).toBe('from 2025')
  })

  it('keeps apart a seatless member and a seatless non-member of one party', () => {
    const runs = getMembershipSeatRuns(
      [
        buildMembership({ parliament: 13 }, [], ['2016-01-15', '2020-06-05'], {
          party: 'Non-partisan',
        }),
        buildMembership({ parliament: 14 }, [], null, {
          party: 'Non-partisan',
          is_member: false,
        }),
      ],
      TERMS
    )

    expect(runs).toHaveLength(2)
  })

  it('gives one year when a run starts and ends in the same year', () => {
    const [run] = getMembershipSeatRuns(
      [
        buildMembership(
          { parliament: 13 },
          ['Bukit Batok'],
          ['2016-05-09', '2016-11-07']
        ),
      ],
      TERMS
    )

    expect(run.years).toBe('2016')
  })
})
