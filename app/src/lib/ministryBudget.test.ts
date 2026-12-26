import type { MinistryBudgetHeadData } from '@/api/offices/getMinistry'
import {
  formatMinistryBudgetYearTitle,
  getMinistryBudgetYears,
  isBudgetYearWithNamedHeads,
} from '@/lib/ministryBudget'
import { expect, test } from 'vitest'

function getBudgetHead(
  financialYear: number,
  headCode: string,
  joinedMinistryName: string | null = null
): MinistryBudgetHeadData {
  return {
    financial_year: financialYear,
    head_code: headCode,
    body_printed: 'MINISTRY OF LAW',
    side: null,
    joined_ministry_name: joinedMinistryName,
    debates: [
      {
        report_slug: `budget-${financialYear}-${headCode}`,
        sitting_date: '1976-03-15',
      },
    ],
  }
}

test('the heads of one year stand together, newest year first', () => {
  const budgetYears = getMinistryBudgetYears([
    getBudgetHead(1977, 'T'),
    getBudgetHead(1965, '1101'),
    getBudgetHead(1965, '02'),
  ])

  expect(
    budgetYears.map(({ financialYear, budgetHeads }) => [
      financialYear,
      budgetHeads.map(({ head_code }) => head_code),
    ])
  ).toEqual([
    [1977, ['T']],
    [1965, ['1101', '02']],
  ])
  expect(budgetYears.map(isBudgetYearWithNamedHeads)).toEqual([false, true])
})

test('a year of a joined ministry names it, even with one head', () => {
  const [budgetYear] = getMinistryBudgetYears([
    getBudgetHead(1975, 'S', 'Law and National Development'),
  ])

  expect(isBudgetYearWithNamedHeads(budgetYear)).toBe(true)
  expect(formatMinistryBudgetYearTitle(budgetYear)).toBe(
    'Budget 1975, Law and National Development'
  )
})
