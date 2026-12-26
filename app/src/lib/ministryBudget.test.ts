import type { MinistryBudgetHeadData } from '@/api/offices/getMinistry'
import {
  getMinistryBudgetYears,
  getUnprintedJoinedMinistryName,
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
})

const JOINED_NAME = 'Law and National Development'

function getJoinedName(
  bodyPrinted: string,
  side: MinistryBudgetHeadData['side'] = null
): string | null {
  const [budgetYear] = getMinistryBudgetYears([
    {
      ...getBudgetHead(1975, 'S', JOINED_NAME),
      body_printed: bodyPrinted,
      side,
    },
  ])
  return getUnprintedJoinedMinistryName(budgetYear)
}

test('a year names its joined ministry only when no debate prints the name', () => {
  expect(getJoinedName('LAND OFFICE')).toBe(JOINED_NAME)
  expect(getJoinedName('MINISTRY OF LAW AND NATIONAL DEVELOPMENT')).toBeNull()
})

test('a development head printing the joined name does not hide it', () => {
  expect(
    getJoinedName('MINISTRY OF LAW AND NATIONAL DEVELOPMENT', 'DEVELOPMENT')
  ).toBe(JOINED_NAME)
})

test('a year of one ministry names no joined ministry', () => {
  const [budgetYear] = getMinistryBudgetYears([getBudgetHead(1977, 'T')])

  expect(getUnprintedJoinedMinistryName(budgetYear)).toBeNull()
})
