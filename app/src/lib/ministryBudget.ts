import type { MinistryBudgetHeadData } from '@/api/offices/getMinistry'
import { formatBudgetTitle } from '@/lib/budget'

export interface MinistryBudgetYear {
  financialYear: number
  joinedMinistryName: string | null
  budgetHeads: MinistryBudgetHeadData[]
}

// The API lists the heads newest year first, so a year's heads stand together
export function getMinistryBudgetYears(
  budgetHeads: MinistryBudgetHeadData[]
): MinistryBudgetYear[] {
  const budgetYears: MinistryBudgetYear[] = []
  for (const budgetHead of budgetHeads) {
    const lastBudgetYear = budgetYears[budgetYears.length - 1]
    if (lastBudgetYear?.financialYear === budgetHead.financial_year) {
      lastBudgetYear.budgetHeads.push(budgetHead)
      continue
    }
    budgetYears.push({
      financialYear: budgetHead.financial_year,
      // NOTE: API answers are cached for an hour, so just after a release one can arrive without joined_ministry_name
      joinedMinistryName: budgetHead.joined_ministry_name ?? null,
      budgetHeads: [budgetHead],
    })
  }
  return budgetYears
}

// Before 1977 a year can split one ministry over several heads, or join two
// ministries under one name. Such a year names each head.
export function isBudgetYearWithNamedHeads({
  joinedMinistryName,
  budgetHeads,
}: MinistryBudgetYear): boolean {
  return budgetHeads.length > 1 || joinedMinistryName !== null
}

export function formatMinistryBudgetYearTitle({
  financialYear,
  joinedMinistryName,
}: MinistryBudgetYear): string {
  const title = formatBudgetTitle(financialYear)
  return joinedMinistryName === null ? title : `${title}, ${joinedMinistryName}`
}

export function isDevelopmentHead({ side }: MinistryBudgetHeadData): boolean {
  return side === 'DEVELOPMENT'
}
