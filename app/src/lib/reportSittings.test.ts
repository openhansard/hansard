import {
  getSittingHeadingId,
  getSittingsToShow,
  groupReportsBySitting,
} from '@/lib/reportSittings'
import { describe, expect, it } from 'vitest'

function buildReport(slug: string, sittingDate: string) {
  return { report_slug: slug, sitting_date: sittingDate }
}

describe('groupReportsBySitting', () => {
  it('returns no sittings for no reports', () => {
    expect(groupReportsBySitting([])).toEqual([])
  })

  it('groups side-by-side reports of one date and keeps the order', () => {
    const sittings = groupReportsBySitting([
      buildReport('a', '2026-11-04'),
      buildReport('b', '2026-11-04'),
      buildReport('c', '2026-10-06'),
    ])
    expect(sittings.map((sitting) => sitting.sittingDate)).toEqual([
      '2026-11-04',
      '2026-10-06',
    ])
    expect(sittings[0].reports.map((report) => report.report_slug)).toEqual([
      'a',
      'b',
    ])
  })

  it('joins a sitting that a page boundary cut once the pages are flattened', () => {
    const firstPage = [buildReport('a', '2026-11-04')]
    const secondPage = [
      buildReport('b', '2026-11-04'),
      buildReport('c', '2026-10-06'),
    ]
    const sittings = groupReportsBySitting([...firstPage, ...secondPage])
    expect(sittings).toHaveLength(2)
    expect(sittings[0].reports).toHaveLength(2)
  })
})

describe('getSittingsToShow', () => {
  const sittings = groupReportsBySitting([
    buildReport('a', '2026-11-04'),
    buildReport('b', '2026-10-06'),
  ])

  it('holds back the last sitting while another page is coming', () => {
    expect(getSittingsToShow(sittings, true).map((s) => s.sittingDate)).toEqual(
      ['2026-11-04']
    )
  })

  it('shows every sitting when no page is coming', () => {
    expect(getSittingsToShow(sittings, false)).toEqual(sittings)
  })

  it('shows nothing when the only sitting is held back', () => {
    expect(getSittingsToShow(sittings.slice(0, 1), true)).toEqual([])
  })
})

describe('getSittingHeadingId', () => {
  it('names the heading by the sitting date', () => {
    expect(getSittingHeadingId('2026-11-04')).toBe('sitting-2026-11-04')
  })
})
