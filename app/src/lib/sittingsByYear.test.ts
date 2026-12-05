import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import type { SittingData } from '@/api/sittings/getAllSittings'
import {
  formatParliamentRunLabel,
  formatSittingCounts,
  getParliamentYearLinks,
  getRunAnchorIds,
  getSittingYearsNewestFirst,
  isRunAnchorId,
  pickActiveYearHash,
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

describe('pickActiveYearHash', () => {
  it('keeps the older Parliament link of the active year', () => {
    expect(pickActiveYearHash(2020, '2020-p13')).toBe('2020-p13')
  })

  it('falls back to the year when the address names another year', () => {
    expect(pickActiveYearHash(2019, '2020-p13')).toBe('2019')
    expect(pickActiveYearHash(2024, '')).toBe('2024')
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
    expect(sittingYear.runs.map(formatParliamentRunLabel)).toEqual([
      'Parliament 14, Session 1, Volume 95',
      'Parliament 13, Session 1, Volume 94',
    ])
    expect(getRunAnchorIds(2020, sittingYear.runs)).toEqual([
      undefined,
      '2020-p13',
    ])
  })

  it('names the Legislative Assembly and a run without a session', () => {
    const [sittingYear] = groupSittingsByYear([
      buildSitting('1955-04-22', 0, 1, { session_number: null }),
    ])
    expect(formatParliamentRunLabel(sittingYear.runs[0])).toBe(
      'Legislative Assembly, Volume 1'
    )
  })
})

describe('formatSittingCounts', () => {
  it('splits the reports into the House and the written ones', () => {
    expect(
      formatSittingCounts(
        buildSitting('2026-08-04', 15, 96, {
          report_count: 198,
          written_answer_count: 184,
        })
      )
    ).toBe('Sitting 33, 198 reports: 14 in the House, 184 written answers')
  })

  it('adds written statements when there are any', () => {
    expect(
      formatSittingCounts(
        buildSitting('2026-10-06', 15, 96, {
          sitting_number: 38,
          report_count: 153,
          written_answer_count: 132,
          written_statement_count: 1,
        })
      )
    ).toBe(
      'Sitting 38, 153 reports: 20 in the House, 132 written answers, 1 written statement'
    )
  })

  it('gives the total alone when nothing was written', () => {
    expect(
      formatSittingCounts(
        buildSitting('1955-04-22', 0, 1, { sitting_number: 1, report_count: 1 })
      )
    ).toBe('Sitting 1, 1 report')
  })

  it('leaves out the sitting number when the record has none', () => {
    expect(
      formatSittingCounts(
        buildSitting('1965-12-08', 1, 24, {
          sitting_number: null,
          report_count: 1234,
          written_answer_count: 1,
        })
      )
    ).toBe('1,234 reports: 1,233 in the House, 1 written answer')
  })
})
