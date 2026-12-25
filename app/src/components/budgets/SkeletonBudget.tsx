import { DEFINED_TERM_CLASS_NAME } from '@/components/layout/PopoverDefinition'
import { Skeleton } from '@/components/ui/skeleton'
import {
  BUDGET_COMMITTEE_HEADING,
  BUDGET_HEADING_CLASS_NAME,
  BUDGET_LIST_CLASS_NAME,
  BUDGET_STATEMENT_HEADING,
  BUDGET_SUPPLY_BILL_HEADING,
  BUDGET_TOTALS_HEADING,
} from '@/constants/budgets/constants'
import { getBudgetBillHeading } from '@/lib/budget'
import type { ReactNode } from 'react'

// A recent year names 16 to 18 heads and one row of heads voted together
const HEAD_ROW_COUNT = 18
const PAIR_ROW_COUNT = 2

interface SkeletonBudgetProps {
  financialYear: number | undefined
}

interface SkeletonBudgetSectionProps {
  heading: ReactNode
  rowCount: number
  listClassName?: string
  hasDetail?: boolean
}

export function SkeletonBudgetSection({
  heading,
  rowCount,
  listClassName = BUDGET_LIST_CLASS_NAME,
  hasDetail = true,
}: SkeletonBudgetSectionProps) {
  return (
    <div className="space-y-2">
      <h2 className={BUDGET_HEADING_CLASS_NAME}>{heading}</h2>
      <ul className={listClassName}>
        {Array.from({ length: rowCount }, (_, index) => (
          <li key={index} className="break-inside-avoid pb-2">
            <div className="flex h-6 items-center">
              <Skeleton className="h-4 w-48 max-w-full" />
            </div>
            {hasDetail && (
              <div className="flex h-4 items-center">
                <Skeleton className="h-3 w-32" />
              </div>
            )}
          </li>
        ))}
      </ul>
    </div>
  )
}

export function SkeletonBudget({ financialYear }: SkeletonBudgetProps) {
  return (
    <div className="space-y-8">
      <SkeletonBudgetSection
        heading={BUDGET_STATEMENT_HEADING}
        rowCount={PAIR_ROW_COUNT}
      />
      <SkeletonBudgetSection
        heading={
          <span className={DEFINED_TERM_CLASS_NAME}>
            {BUDGET_COMMITTEE_HEADING}
          </span>
        }
        rowCount={HEAD_ROW_COUNT}
      />
      <SkeletonBudgetSection
        heading={BUDGET_TOTALS_HEADING}
        rowCount={PAIR_ROW_COUNT}
      />
      <SkeletonBudgetSection
        heading={
          financialYear === undefined
            ? BUDGET_SUPPLY_BILL_HEADING
            : getBudgetBillHeading(financialYear)
        }
        rowCount={PAIR_ROW_COUNT}
      />
    </div>
  )
}
