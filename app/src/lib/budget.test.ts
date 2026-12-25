import type { BudgetDebateData, BudgetTotalData } from '@/api/budgets/getBudget'
import { BillStage } from '@/constants/bills/enums'
import {
  formatBudgetHeadDocumentTitle,
  formatBudgetHeadPath,
  formatBudgetHeads,
  formatBudgetPapers,
  getBudgetBillHeading,
  getBudgetHeadName,
  getBudgetHeadParams,
  getBudgetPeriodFacts,
  getBudgetReadingLabels,
  getFirstDebateOfEachDate,
  getReportBudgetYear,
  getSupplyActBudgetYear,
  isBudgetHeadPathInOtherCase,
  parseBudgetHeadCode,
  parseBudgetYear,
} from '@/lib/budget'
import { describe, expect, it } from 'vitest'

function buildDebate(
  reportSlug: string,
  sittingDate: string
): BudgetDebateData {
  return { report_slug: reportSlug, sitting_date: sittingDate }
}

function buildTotal(
  side: BudgetTotalData['side'],
  paperPrinted: string | null
): BudgetTotalData {
  return {
    side,
    amount_printed: '$1',
    paper_printed: paperPrinted,
    report_slug: 'budget-1',
    wording_printed: null,
  }
}

describe('getFirstDebateOfEachDate', () => {
  it('gives one debate for each sitting date, the first of that day', () => {
    const debates = getFirstDebateOfEachDate([
      buildDebate('budget-1', '2026-02-27'),
      buildDebate('budget-2', '2026-02-27'),
      buildDebate('budget-3', '2026-03-02'),
    ])

    expect(debates.map((debate) => debate.report_slug)).toEqual([
      'budget-1',
      'budget-3',
    ])
  })
})

describe('getBudgetPeriodFacts', () => {
  const budget = {
    financial_year: 1960,
    period_printed: null,
    first_sitting_date: '1959-11-25',
  }

  it('gives the printed period', () => {
    expect(
      getBudgetPeriodFacts({ ...budget, period_printed: '1960 to 1961' })
    ).toEqual(['Financial year 1960 to 1961'])
  })

  it('names the year of a Budget that began the year before', () => {
    expect(getBudgetPeriodFacts(budget)).toEqual([
      'The record names 1960 as the year covered.',
    ])
  })

  it('says nothing where the first report is dated in the year', () => {
    expect(
      getBudgetPeriodFacts({ ...budget, first_sitting_date: '1960-02-25' })
    ).toEqual([])
  })
})

describe('formatBudgetHeads', () => {
  it('names one head in the singular', () => {
    expect(formatBudgetHeads(['B'])).toBe('Head B')
  })

  it('lists several heads as printed', () => {
    expect(formatBudgetHeads(['B', 'D 43', '0101'])).toBe(
      'Heads B, D 43, and 0101'
    )
  })
})

describe('formatBudgetPapers', () => {
  it('prints a paper both sides share once', () => {
    expect(
      formatBudgetPapers([
        buildTotal('MAIN', 'Cmd 4 of 2026'),
        buildTotal('DEVELOPMENT', 'Cmd 4 of 2026'),
      ])
    ).toEqual(['Estimates in Paper Cmd 4 of 2026'])
  })

  it.each([
    ['Cmd 32 of 2025', 'Cmd. 32 of 2025'],
    ['Cmd. 6 of 1982', 'Cmd.6 of 1982'],
  ])('takes %s and %s for one paper', (firstPrint, secondPrint) => {
    expect(
      formatBudgetPapers([
        buildTotal('MAIN', firstPrint),
        buildTotal('DEVELOPMENT', secondPrint),
      ])
    ).toEqual([`Estimates in Paper ${firstPrint}`])
  })

  it('names the Development Estimates paper when it has its own', () => {
    expect(
      formatBudgetPapers([
        buildTotal(null, 'Cmd. 26 of 1966'),
        buildTotal('DEVELOPMENT', 'Cmd. 27 of 1966'),
        buildTotal('MAIN', null),
      ])
    ).toEqual([
      'Estimates in Paper Cmd. 26 of 1966',
      'Development Estimates in Paper Cmd. 27 of 1966',
    ])
  })
})

describe('getBudgetBillHeading', () => {
  it('names the Appropriation Bill to 1963 and the Supply Bill from 1964', () => {
    expect(getBudgetBillHeading(1963)).toBe('Appropriation Bill')
    expect(getBudgetBillHeading(1964)).toBe('Supply Bill')
  })
})

describe('getBudgetReadingLabels', () => {
  it('shows the printed title of a report with no reading stage', () => {
    expect(
      getBudgetReadingLabels([
        {
          report_slug: 'bill-1',
          title: 'SUPPLY BILL',
          stages: [BillStage.FIRST_READING],
          sitting_date: '1970-03-09',
        },
        {
          report_slug: 'bill-2',
          title: 'CONSIDERATION OF MORE THAN ONE ITEM OF SUPPLY BILL',
          stages: [],
          sitting_date: '1970-03-30',
        },
      ])
    ).toEqual([
      'First reading',
      'CONSIDERATION OF MORE THAN ONE ITEM OF SUPPLY BILL',
    ])
  })
})

describe('parseBudgetYear', () => {
  it('reads a four digit year and nothing else', () => {
    expect(parseBudgetYear('2026')).toBe(2026)
    expect(parseBudgetYear('26')).toBeUndefined()
    expect(parseBudgetYear('2026a')).toBeUndefined()
    expect(parseBudgetYear('0000')).toBeUndefined()
  })
})

describe('getSupplyActBudgetYear', () => {
  it('reads the year from a main Supply Act address only', () => {
    expect(getSupplyActBudgetYear('SA2026')).toBe('2026')
    expect(getSupplyActBudgetYear('SSA2026')).toBeUndefined()
    expect(getSupplyActBudgetYear('SA1965-N1')).toBeUndefined()
  })
})

describe('getReportBudgetYear', () => {
  it('gives the year the report belongs to', () => {
    expect(getReportBudgetYear({ budget_financial_year: 2026 })).toBe('2026')
  })

  it('gives none for a report of no Budget', () => {
    expect(getReportBudgetYear({ budget_financial_year: null })).toBeUndefined()
  })

  it('gives none for an answer cached without the field', () => {
    expect(getReportBudgetYear({})).toBeUndefined()
  })
})

describe('parseBudgetHeadCode', () => {
  it.each([
    ['v', 'v'],
    ['V', 'v'],
    ['LI', 'li'],
    ['0601', '0601'],
    ['7', '7'],
  ])('reads %s as %s', (codeText, code) => {
    expect(parseBudgetHeadCode(codeText)).toBe(code)
  })

  it.each(['', 'abc', 'd43', '12345', 'v '])('rejects "%s"', (codeText) => {
    expect(parseBudgetHeadCode(codeText)).toBeUndefined()
  })
})

describe('getBudgetHeadParams', () => {
  it('gives the lower-case address of a row with a head code', () => {
    expect(getBudgetHeadParams(2026, 'V')).toEqual({ year: '2026', code: 'v' })
    expect(formatBudgetHeadPath(2026, 'v')).toBe('/budgets/2026/head-v')
  })

  it.each([null, undefined])('gives no address when the code is %s', (code) => {
    expect(getBudgetHeadParams(2026, code)).toBeUndefined()
  })
})

describe('getBudgetHeadName', () => {
  const head = { body_printed: 'Ministry of Health', head_printed: 'O' }

  it('gives the printed body', () => {
    expect(getBudgetHeadName(head)).toBe('Ministry of Health')
    expect(
      formatBudgetHeadDocumentTitle({ ...head, financial_year: 1985 })
    ).toBe('Ministry of Health, Head O, Budget 1985')
  })

  it('gives the head where no body is printed', () => {
    expect(getBudgetHeadName({ ...head, body_printed: null })).toBe('Head O')
  })
})

describe('isBudgetHeadPathInOtherCase', () => {
  const headPath = '/budgets/2026/head-v'

  it.each(['/budgets/2026/head-V', '/budgets/2026/HEAD-V'])(
    'redirects %s',
    (pathname) => {
      expect(isBudgetHeadPathInOtherCase(pathname, headPath)).toBe(true)
    }
  )

  it.each([headPath, '/reports/budget-2894', '/budgets/2026'])(
    'leaves %s alone',
    (pathname) => {
      expect(isBudgetHeadPathInOtherCase(pathname, headPath)).toBe(false)
    }
  )
})
