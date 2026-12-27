import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import type { SittingData } from '@/api/sittings/getAllSittings'
import { LEGISLATIVE_ASSEMBLIES } from '@/lib/__fixtures__/legislativeAssemblies'
import {
  buildSittingsLink,
  getParliamentYearLinks,
  getRunAnchorId,
  getRunAnchorIds,
  getSittingYearsNewestFirst,
  groupYearsByDecade,
  isRunAnchorId,
  pickLegislativeAssemblyYearLink,
  pickParliamentYearLink,
  pickStartYear,
  sortSittingsNewestFirst,
} from '@/lib/sittingsByYear'
import { groupSittingsByYear } from '@/lib/sittingYears'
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

function buildSitting(
  sittingDate: string,
  parliamentNumber: number,
  volumeNumber: number,
  overrides: Partial<SittingData> = {}
): SittingData {
  return {
    sitting_date: sittingDate,
    parliament_number: parliamentNumber,
    legislative_assembly_election_year: null,
    volume_number: volumeNumber,
    sitting_number: 33,
    session_number: 1,
    report_count: 40,
    written_answer_count: 0,
    written_statement_count: 0,
    chamber_titles: [],
    ...overrides,
  }
}

const PARLIAMENTS = [
  buildParliament(13, '2016-01-15', '2020-04-07'),
  buildParliament(14, '2020-08-31', '2025-04-08'),
]

describe('getParliamentYearLinks', () => {
  it('lists Parliaments and their years newest first', () => {
    const links = getParliamentYearLinks(PARLIAMENTS, [])
    expect(links.map((group) => group.parliamentNumber)).toEqual([14, 13])
    expect(links[0].yearLinks.map((link) => link.year)).toEqual([
      2025, 2024, 2023, 2022, 2021, 2020,
    ])
  })

  it('links the older Parliament of a shared year to its run label', () => {
    const [newer, older] = getParliamentYearLinks(PARLIAMENTS, [])
    expect(newer.yearLinks[newer.yearLinks.length - 1]).toEqual({
      year: 2020,
      hash: '2020',
    })
    expect(older.yearLinks[0]).toEqual({ year: 2020, hash: '2020-p13' })
    expect(older.yearLinks[1]).toEqual({ year: 2019, hash: '2019' })
  })

  it('gives each year once to the year bar', () => {
    expect(
      getSittingYearsNewestFirst(getParliamentYearLinks(PARLIAMENTS, []))
    ).toEqual([2025, 2024, 2023, 2022, 2021, 2020, 2019, 2018, 2017, 2016])
  })
})

describe('getParliamentYearLinks with Assembly terms', () => {
  const parliaments = [
    buildParliament(0, '1955-04-22', '1965-06-16'),
    buildParliament(1, '1965-12-08', '1968-01-24'),
  ]
  const links = getParliamentYearLinks(parliaments, LEGISLATIVE_ASSEMBLIES)

  it('lists each term in place of the whole Assembly, newest first', () => {
    expect(
      links.map((group) => [
        group.parliamentNumber,
        group.legislativeAssemblyElectionYear,
      ])
    ).toEqual([
      [1, null],
      [0, 1963],
      [0, 1959],
      [0, 1955],
    ])
  })

  it('links the older term of a shared year to its run label', () => {
    const [, term1963, term1959, term1955] = links
    expect(term1963.yearLinks[0]).toEqual({ year: 1965, hash: '1965-a1963' })
    expect(term1959.yearLinks.find((link) => link.year === 1963)).toEqual({
      year: 1963,
      hash: '1963-a1959',
    })
    expect(term1959.yearLinks.find((link) => link.year === 1959)).toEqual({
      year: 1959,
      hash: '1959',
    })
    expect(term1955.yearLinks.find((link) => link.year === 1959)).toEqual({
      year: 1959,
      hash: '1959-a1955',
    })
  })

  it('keeps the whole Assembly while the terms are not loaded', () => {
    expect(
      getParliamentYearLinks(parliaments, []).map(
        (group) => group.parliamentNumber
      )
    ).toEqual([1, 0])
  })
})

describe('isRunAnchorId', () => {
  it('tells a run label apart from a year heading', () => {
    expect(isRunAnchorId('2020-p13')).toBe(true)
    expect(isRunAnchorId('2020')).toBe(false)
    expect(isRunAnchorId('')).toBe(false)
  })

  it('accepts a term run label and rejects an unknown kind', () => {
    expect(isRunAnchorId('1959-a1959')).toBe(true)
    expect(isRunAnchorId('1959-x1')).toBe(false)
  })
})

describe('getRunAnchorId', () => {
  it('names a term run by its election year', () => {
    expect(getRunAnchorId(1959, 0, 1959)).toBe('1959-a1959')
    expect(getRunAnchorId(1959, 0, 1955)).toBe('1959-a1955')
  })

  it('names a Parliament run by its number', () => {
    expect(getRunAnchorId(2020, 13, null)).toBe('2020-p13')
  })
})

describe('pickStartYear', () => {
  it('starts at the chosen year when it has sittings', () => {
    expect(pickStartYear(1990, '', [2026, 1990, 1955])).toBe(1990)
  })

  it('starts at the year the address links to', () => {
    expect(pickStartYear(2026, '2025', [2026, 2025])).toBe(2025)
    expect(pickStartYear(undefined, '2020-p13', [2026, 2020])).toBe(2020)
  })

  it('starts at the newest year without a year or with one out of range', () => {
    expect(pickStartYear(undefined, '', [2026, 2025])).toBe(2026)
    expect(pickStartYear(3000, '3000', [2026, 2025])).toBe(2026)
  })
})

describe('pickParliamentYearLink', () => {
  const parliamentYearLinks = getParliamentYearLinks(PARLIAMENTS, [])

  it("opens on the Parliament's run in the year the link names", () => {
    expect(pickParliamentYearLink(parliamentYearLinks, 13, '2020')).toEqual({
      year: 2020,
      hash: '2020-p13',
    })
    expect(pickParliamentYearLink(parliamentYearLinks, 14, '2021')).toEqual({
      year: 2021,
      hash: '2021',
    })
  })

  it("opens on the Parliament's last year without a year in its range", () => {
    expect(pickParliamentYearLink(parliamentYearLinks, 14, '')).toEqual({
      year: 2025,
      hash: '2025',
    })
    expect(pickParliamentYearLink(parliamentYearLinks, 13, '2024')).toEqual({
      year: 2020,
      hash: '2020-p13',
    })
  })

  it('finds nothing for a Parliament the archive lacks', () => {
    expect(pickParliamentYearLink(parliamentYearLinks, 99, '')).toBeUndefined()
  })
})

describe('pickLegislativeAssemblyYearLink', () => {
  const parliamentYearLinks = getParliamentYearLinks(
    [buildParliament(1, '1965-12-08', '1968-01-24')],
    LEGISLATIVE_ASSEMBLIES
  )

  it("opens on the term's run in the year the link names", () => {
    expect(
      pickLegislativeAssemblyYearLink(parliamentYearLinks, 1955, '1959-a1955')
    ).toEqual({ year: 1959, hash: '1959-a1955' })
    expect(
      pickLegislativeAssemblyYearLink(parliamentYearLinks, 1959, '1959-a1959')
    ).toEqual({ year: 1959, hash: '1959' })
  })

  it("opens on the term's last year without a year in its range", () => {
    expect(
      pickLegislativeAssemblyYearLink(parliamentYearLinks, 1963, '')
    ).toEqual({ year: 1965, hash: '1965-a1963' })
  })

  it('finds nothing for a term the archive lacks', () => {
    expect(
      pickLegislativeAssemblyYearLink(parliamentYearLinks, 1950, '')
    ).toBeUndefined()
  })

  it('lets an old whole-Assembly link land on a year inside a term', () => {
    expect(pickParliamentYearLink(parliamentYearLinks, 0, '1960')).toEqual({
      year: 1960,
      hash: '1960',
    })
  })
})

describe('getRunAnchorIds', () => {
  it('marks the first run of the older Parliament in a shared year', () => {
    const [sittingYear] = groupSittingsByYear(
      sortSittingsNewestFirst([
        buildSitting('2020-01-06', 13, 94),
        buildSitting('2020-04-07', 13, 94),
        buildSitting('2020-08-31', 14, 95),
        buildSitting('2020-09-01', 14, 95),
      ])
    )
    expect(getRunAnchorIds(2020, sittingYear.runs)).toEqual([
      undefined,
      '2020-p13',
    ])
  })

  it('marks the older term of a shared year by its election year', () => {
    const [sittingYear] = groupSittingsByYear(
      sortSittingsNewestFirst([
        buildSitting('1959-03-19', 0, 1, {
          legislative_assembly_election_year: 1955,
        }),
        buildSitting('1959-07-01', 0, 1, {
          legislative_assembly_election_year: 1959,
        }),
      ])
    )
    expect(getRunAnchorIds(1959, sittingYear.runs)).toEqual([
      undefined,
      '1959-a1955',
    ])
  })
})

describe('groupYearsByDecade', () => {
  it('splits years newest first at each decade', () => {
    expect(groupYearsByDecade([2021, 2020, 2019, 1960, 1959, 1955])).toEqual([
      [2021, 2020],
      [2019],
      [1960],
      [1959, 1955],
    ])
  })

  it('returns nothing for no years', () => {
    expect(groupYearsByDecade([])).toEqual([])
  })
})

describe('buildSittingsLink', () => {
  it("opens a Parliament at the sitting's year", () => {
    expect(
      buildSittingsLink({
        parliamentNumber: 15,
        legislativeAssemblyElectionYear: null,
        year: 2026,
      })
    ).toEqual({
      to: '/sittings',
      search: { parliament: 15 },
      hash: '2026',
    })
  })

  it("opens an Assembly term at its run in the sitting's year", () => {
    expect(
      buildSittingsLink({
        parliamentNumber: 0,
        legislativeAssemblyElectionYear: 1959,
        year: 1960,
      })
    ).toEqual({
      to: '/sittings',
      search: { assembly: 1959 },
      hash: '1960-a1959',
    })
  })
})
