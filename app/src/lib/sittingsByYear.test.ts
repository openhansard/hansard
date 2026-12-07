import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import type { SittingData } from '@/api/sittings/getAllSittings'
import {
  getParliamentYearLinks,
  getRunAnchorIds,
  getSittingYearsNewestFirst,
  groupYearsByDecade,
  isRunAnchorId,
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
    const links = getParliamentYearLinks(PARLIAMENTS)
    expect(links.map((group) => group.parliamentNumber)).toEqual([14, 13])
    expect(links[0].yearLinks.map((link) => link.year)).toEqual([
      2025, 2024, 2023, 2022, 2021, 2020,
    ])
  })

  it('links the older Parliament of a shared year to its run label', () => {
    const [newer, older] = getParliamentYearLinks(PARLIAMENTS)
    expect(newer.yearLinks[newer.yearLinks.length - 1]).toEqual({
      year: 2020,
      hash: '2020',
    })
    expect(older.yearLinks[0]).toEqual({ year: 2020, hash: '2020-p13' })
    expect(older.yearLinks[1]).toEqual({ year: 2019, hash: '2019' })
  })

  it('gives each year once to the year bar', () => {
    expect(
      getSittingYearsNewestFirst(getParliamentYearLinks(PARLIAMENTS))
    ).toEqual([2025, 2024, 2023, 2022, 2021, 2020, 2019, 2018, 2017, 2016])
  })
})

describe('isRunAnchorId', () => {
  it('tells a run label apart from a year heading', () => {
    expect(isRunAnchorId('2020-p13')).toBe(true)
    expect(isRunAnchorId('2020')).toBe(false)
    expect(isRunAnchorId('')).toBe(false)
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
  const parliamentYearLinks = getParliamentYearLinks(PARLIAMENTS)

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
