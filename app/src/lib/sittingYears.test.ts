import type { SittingData } from '@/api/sittings/getAllSittings'
import { groupSittingsByYear, pickActiveYear } from '@/lib/sittingYears'
import { describe, expect, it } from 'vitest'

function buildSitting(
  sittingDate: string,
  parliamentNumber: number,
  overrides: Partial<SittingData> = {}
): SittingData {
  return {
    sitting_date: sittingDate,
    parliament_number: parliamentNumber,
    legislative_assembly_election_year: null,
    volume_number: 1,
    sitting_number: 1,
    session_number: 1,
    report_count: 3,
    written_answer_count: 0,
    written_statement_count: 0,
    chamber_titles: [],
    ...overrides,
  }
}

function summariseYears(sittings: SittingData[]) {
  return groupSittingsByYear(sittings).map((sittingYear) => ({
    year: sittingYear.year,
    runs: sittingYear.runs.map((run) => ({
      parliament: run.parliamentNumber,
      hasLabel: run.hasParliamentLabel,
      rowCount: run.sittings.length,
    })),
  }))
}

describe('groupSittingsByYear', () => {
  it('labels a Parliament only in the first year it shows in', () => {
    expect(
      summariseYears([
        buildSitting('2026-10-07', 15),
        buildSitting('2026-01-12', 15),
        buildSitting('2025-11-06', 15),
      ])
    ).toEqual([
      {
        year: 2026,
        runs: [{ parliament: 15, hasLabel: true, rowCount: 2 }],
      },
      {
        year: 2025,
        runs: [{ parliament: 15, hasLabel: false, rowCount: 1 }],
      },
    ])
  })

  it('labels the older Parliament where it starts in a shared year', () => {
    expect(
      summariseYears([
        buildSitting('2021-01-04', 14),
        buildSitting('2020-09-01', 14),
        buildSitting('2020-04-07', 13),
        buildSitting('2019-11-04', 13),
      ])
    ).toEqual([
      { year: 2021, runs: [{ parliament: 14, hasLabel: true, rowCount: 1 }] },
      {
        year: 2020,
        runs: [
          { parliament: 14, hasLabel: false, rowCount: 1 },
          { parliament: 13, hasLabel: true, rowCount: 1 },
        ],
      },
      { year: 2019, runs: [{ parliament: 13, hasLabel: false, rowCount: 1 }] },
    ])
  })

  it('keeps one run when the session or volume changes', () => {
    const [sittingYear] = groupSittingsByYear([
      buildSitting('1986-03-20', 6, { session_number: 2, volume_number: 47 }),
      buildSitting('1986-03-18', 6, { session_number: null }),
      buildSitting('1986-01-10', 6, { volume_number: 46 }),
    ])
    expect(sittingYear.runs).toHaveLength(1)
  })

  it('returns nothing for no rows', () => {
    expect(groupSittingsByYear([])).toEqual([])
  })

  it('keeps the order it was given', () => {
    const sittings = [
      buildSitting('1960-01-05', 0),
      buildSitting('1959-07-01', 0),
      buildSitting('1959-03-19', 0),
    ]
    const flattened = groupSittingsByYear(sittings).flatMap((sittingYear) =>
      sittingYear.runs.flatMap((run) => run.sittings)
    )
    expect(flattened).toEqual(sittings)
  })
})

describe('pickActiveYear', () => {
  it('returns the linked year while it is on screen', () => {
    expect(pickActiveYear([1964, 1965], [1964, 1965], '1965')).toBe(1965)
  })

  it('returns the first visible year for an empty hash', () => {
    expect(pickActiveYear([1964, 1965], [1964, 1965], '')).toBe(1964)
  })

  it('ignores a hash that is not one of the years', () => {
    expect(pickActiveYear([1964, 1965], [1964, 1965], '2026')).toBe(1964)
  })

  it('returns the visible year when the linked year is off screen', () => {
    expect(pickActiveYear([1961, 1962, 1963], [1963], '1961')).toBe(1963)
  })

  it('returns the first year when nothing is visible', () => {
    expect(pickActiveYear([1961, 1962], [], '')).toBe(1961)
  })
})
