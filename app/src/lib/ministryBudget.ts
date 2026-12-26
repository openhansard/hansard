import type { MinistryBudgetHeadData } from '@/api/offices/getMinistry'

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

export function isDevelopmentHead({ side }: MinistryBudgetHeadData): boolean {
  return side === 'DEVELOPMENT'
}

// Before 1977 a year can file two ministries under one joined name. It is
// named beside the year only where no debate of that year prints it.
export function getUnprintedJoinedMinistryName({
  joinedMinistryName,
  budgetHeads,
}: MinistryBudgetYear): string | null {
  if (joinedMinistryName === null) return null
  const isPrinted = budgetHeads.some(
    (budgetHead) =>
      !isDevelopmentHead(budgetHead) &&
      budgetHead.body_printed
        ?.toLowerCase()
        .includes(joinedMinistryName.toLowerCase())
  )
  return isPrinted ? null : joinedMinistryName
}
