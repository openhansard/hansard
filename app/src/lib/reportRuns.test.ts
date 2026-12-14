import { ReportType } from '@/constants/reports/enums'
import { groupReportsIntoTypeRuns } from '@/lib/reportRuns'
import { describe, expect, it } from 'vitest'

function buildReport(slug: string, reportType: ReportType) {
  return { report_slug: slug, report_type: reportType }
}

describe('groupReportsIntoTypeRuns', () => {
  it('returns no runs for no reports', () => {
    expect(groupReportsIntoTypeRuns([])).toEqual([])
  })

  it('puts consecutive reports of one type in one run', () => {
    const reports = [
      buildReport('a', ReportType.ORAL_ANSWER),
      buildReport('b', ReportType.ORAL_ANSWER),
    ]
    expect(groupReportsIntoTypeRuns(reports)).toEqual([
      { reportType: ReportType.ORAL_ANSWER, reports },
    ])
  })

  it('starts a new run when the type changes and keeps the order', () => {
    const runs = groupReportsIntoTypeRuns([
      buildReport('a', ReportType.ORAL_ANSWER),
      buildReport('b', ReportType.WRITTEN_ANSWER),
      buildReport('c', ReportType.ORAL_ANSWER),
    ])
    expect(runs.map((run) => run.reports.map((r) => r.report_slug))).toEqual([
      ['a'],
      ['b'],
      ['c'],
    ])
  })
})
