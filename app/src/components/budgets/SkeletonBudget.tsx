import { BreadcrumbBudget } from '@/components/budgets/BreadcrumbBudget'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { DEFINED_TERM_CLASS_NAME } from '@/components/layout/PopoverDefinition'
import { SkeletonPageHeader } from '@/components/layout/SkeletonPageHeader'
import { Skeleton } from '@/components/ui/skeleton'
import {
  BUDGET_COMMITTEE_HEADING,
  BUDGET_HEADING_CLASS_NAME,
  BUDGET_STATEMENT_HEADING,
  BUDGET_TOTALS_HEADING,
} from '@/constants/budgets/constants'
import {
  CONTACT_EMAIL,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { formatBudgetTitle, getBudgetBillHeading } from '@/lib/budget'
import type { ReactNode } from 'react'

// A recent year names 16 to 18 heads and one row of heads voted together
const HEAD_ROW_COUNT = 18
const PAIR_ROW_COUNT = 2

interface SkeletonBudgetProps {
  year: string
}

interface SkeletonBudgetSectionProps {
  heading: ReactNode
  rowCount: number
}

function SkeletonBudgetSection({
  heading,
  rowCount,
}: SkeletonBudgetSectionProps) {
  return (
    <div className="space-y-2">
      <h2 className={BUDGET_HEADING_CLASS_NAME}>{heading}</h2>
      <ul className="gap-x-8 sm:columns-2 lg:columns-3">
        {Array.from({ length: rowCount }, (_, index) => (
          <li key={index} className="break-inside-avoid pb-2">
            <div className="flex h-6 items-center">
              <Skeleton className="h-4 w-48 max-w-full" />
            </div>
            <div className="flex h-4 items-center">
              <Skeleton className="h-3 w-32" />
            </div>
          </li>
        ))}
      </ul>
    </div>
  )
}

export function SkeletonBudget({ year }: SkeletonBudgetProps) {
  return (
    <div className="flex-1 space-y-8">
      <SkeletonPageHeader
        title={formatBudgetTitle(year)}
        titleAction={<ButtonCopyLink path={`/budgets/${year}`} />}
        descriptionLineCount={0}
        breadcrumb={<BreadcrumbBudget name={formatBudgetTitle(year)} />}
        belowDescription={
          <div className="flex flex-wrap gap-x-5 gap-y-1">
            <Skeleton className="h-5 w-72 max-w-full" />
            <Skeleton className="h-5 w-56" />
          </div>
        }
      />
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
        heading={getBudgetBillHeading(Number(year))}
        rowCount={PAIR_ROW_COUNT}
      />
      <div className="border-separator border-t pt-4">
        {CONTACT_EMAIL && (
          <p className="text-sm print:hidden">
            <span className={UNDERLINED_LINK_CLASS_NAME}>Report an error</span>
          </p>
        )}
      </div>
    </div>
  )
}
