import type { ReportDebateReportData } from '@/api/reports/getReport'
import { ReportType } from '@/constants/reports/enums'
import {
  getDebateReportLabels,
  getDebateTimelineRows,
} from '@/lib/debateTimeline'
import { describe, expect, it } from 'vitest'

function buildReport(
  slug: string,
  sittingDate: string,
  reportType: ReportType,
  title: string
): ReportDebateReportData {
  return {
    report_slug: slug,
    sitting_date: sittingDate,
    title,
    report_type: reportType,
  }
}

const CPF_TITLE = 'RETUNING THE CPF'
const CPF_APPENDIX_TITLE = 'APPENDIX - RETUNING THE CPF'

const CPF_DEBATE = [
  buildReport(
    'ministerial-statement-1',
    '2003-08-28',
    ReportType.MINISTERIAL_STATEMENT,
    CPF_TITLE
  ),
  buildReport('motion-1', '2003-08-28', ReportType.MOTION, CPF_TITLE),
  buildReport('motion-2', '2003-08-29', ReportType.MOTION, CPF_TITLE),
  buildReport('motion-3', '2003-08-29', ReportType.MOTION, CPF_APPENDIX_TITLE),
  buildReport('motion-4', '2003-09-01', ReportType.MOTION, CPF_TITLE),
  buildReport('motion-5', '2003-09-01', ReportType.MOTION, CPF_APPENDIX_TITLE),
  buildReport(
    'ministerial-statement-2',
    '2003-09-02',
    ReportType.MINISTERIAL_STATEMENT,
    CPF_TITLE
  ),
]

const AI_TITLE =
  'An Artificial Intelligence (AI) Transition with No Jobless Growth'

const AI_DEBATE = [
  buildReport('motion-2970', '2026-05-05', ReportType.MOTION, AI_TITLE),
  buildReport('motion-2976', '2026-05-06', ReportType.MOTION, AI_TITLE),
  buildReport('motion-2978', '2026-05-06', ReportType.MOTION, AI_TITLE),
]

const POPULATION_TITLE = 'A Sustainable Population for A Dynamic Singapore'

const POPULATION_DEBATE = [
  ['motion-86', '2013-02-04'],
  ['motion-88', '2013-02-04'],
  ['motion-89', '2013-02-05'],
  ['motion-91', '2013-02-05'],
  ['motion-93', '2013-02-05'],
  ['motion-281', '2013-02-06'],
  ['motion-283', '2013-02-06'],
  ['motion-95', '2013-02-07'],
  ['motion-97', '2013-02-07'],
  ['motion-99', '2013-02-07'],
  ['motion-102', '2013-02-08'],
  ['motion-104', '2013-02-08'],
  ['motion-106', '2013-02-08'],
].map(([slug, sittingDate]) =>
  buildReport(slug, sittingDate, ReportType.MOTION, POPULATION_TITLE)
)

const BUDGET_DEBATE = [
  buildReport(
    'budget-1',
    '2023-02-14',
    ReportType.BUDGET,
    'Annual Budget Statement'
  ),
  buildReport(
    'budget-2',
    '2023-02-22',
    ReportType.BUDGET,
    'Debate on Annual Budget Statement'
  ),
  buildReport(
    'budget-3',
    '2023-02-22',
    ReportType.BUDGET,
    'Debate on Annual Budget Statement'
  ),
  buildReport(
    'budget-4',
    '2023-02-23',
    ReportType.BUDGET,
    'Debate on Annual Budget Statement'
  ),
]

const PRESIDENT_ADDRESS_DEBATE = [
  buildReport(
    'president-address-1',
    '2023-04-17',
    ReportType.PRESIDENT_ADDRESS,
    "Debate on President's Address"
  ),
  buildReport(
    'president-address-2',
    '2023-04-17',
    ReportType.PRESIDENT_ADDRESS,
    "Debate on President's Address"
  ),
  buildReport(
    'president-address-3',
    '2023-04-18',
    ReportType.PRESIDENT_ADDRESS,
    "Debate on President's Address"
  ),
]

describe('getDebateReportLabels', () => {
  it('opens a debate on a ministerial statement with the statement, then the debate', () => {
    expect(getDebateReportLabels(CPF_DEBATE)).toEqual([
      'Ministerial statement',
      'Debate',
      'Debate continued',
      'Appendix',
      'Debate continued',
      'Appendix',
      'Debate continued',
    ])
  })

  it('opens a motion debate on the motion and continues every later report', () => {
    expect(getDebateReportLabels(AI_DEBATE)).toEqual([
      'Motion',
      'Debate continued',
      'Debate continued',
    ])
  })

  it('labels every report after the motion of a five-day debate Debate continued', () => {
    expect(getDebateReportLabels(POPULATION_DEBATE)).toEqual([
      'Motion',
      ...Array<string>(12).fill('Debate continued'),
    ])
  })

  it('opens the Budget debate on the Budget statement, then the debate', () => {
    expect(getDebateReportLabels(BUDGET_DEBATE)).toEqual([
      'Budget',
      'Debate',
      'Debate continued',
      'Debate continued',
    ])
  })

  it("opens the President's Address debate on Debate, not on the name of the address", () => {
    expect(getDebateReportLabels(PRESIDENT_ADDRESS_DEBATE)).toEqual([
      'Debate',
      'Debate continued',
      'Debate continued',
    ])
  })

  it.each([ReportType.MISC, ReportType.YANG_DI_MESSAGE])(
    'opens a debate on the speech that opened a session, typed %s, on Debate and keeps its appendix',
    (reportType) => {
      const title = "YANG DI-PERTUAN NEGARA'S SPEECH"
      expect(
        getDebateReportLabels([
          buildReport('a', '1960-08-03', reportType, title),
          buildReport('b', '1960-08-04', ReportType.PRESIDENT_ADDRESS, title),
          buildReport('c', '1960-08-11', reportType, `APPENDIX - ${title}`),
        ])
      ).toEqual(['Debate', 'Debate continued', 'Appendix'])
    }
  )

  it('does not take an appendix for the debate that follows a statement', () => {
    expect(
      getDebateReportLabels([
        buildReport('a', '2003-08-28', ReportType.MINISTERIAL_STATEMENT, 'X'),
        buildReport('b', '2003-08-28', ReportType.MOTION, 'APPENDICES - X'),
        buildReport('c', '2003-08-29', ReportType.MOTION, 'X'),
      ])
    ).toEqual(['Ministerial statement', 'Appendix', 'Debate'])
  })
})

describe('getDebateTimelineRows', () => {
  it('gives each report a row with its slug, date and label, in the order sent', () => {
    expect(getDebateTimelineRows(AI_DEBATE)).toEqual([
      {
        reportSlug: 'motion-2970',
        sittingDate: '2026-05-05',
        label: 'Motion',
        billTextUrl: null,
      },
      {
        reportSlug: 'motion-2976',
        sittingDate: '2026-05-06',
        label: 'Debate continued',
        billTextUrl: null,
      },
      {
        reportSlug: 'motion-2978',
        sittingDate: '2026-05-06',
        label: 'Debate continued',
        billTextUrl: null,
      },
    ])
  })

  it('keeps the order of reports that share a date', () => {
    expect(
      getDebateTimelineRows(POPULATION_DEBATE).map((row) => row.reportSlug)
    ).toEqual(POPULATION_DEBATE.map((report) => report.report_slug))
  })
})
