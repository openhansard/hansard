import type { MinistryBudgetHeadData } from '@/api/offices/getMinistry'
import { RowBudgetEntry } from '@/components/budgets/RowBudgetEntry'
import { TextBudgetDebateLinks } from '@/components/budgets/TextBudgetDebateLinks'
import { BUDGET_HEAD_LIST_CLASS_NAME } from '@/constants/budgets/constants'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import {
  formatBudgetHeads,
  formatBudgetTitle,
  getBudgetHeadParams,
} from '@/lib/budget'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface ListMinistryBudgetHeadsProps {
  budgetHeads: MinistryBudgetHeadData[]
}

function RowMinistryBudgetHead({
  budgetHead,
}: {
  budgetHead: MinistryBudgetHeadData
}) {
  const title = formatBudgetTitle(budgetHead.financial_year)
  const headLabel =
    budgetHead.head_code === null
      ? null
      : formatBudgetHeads([budgetHead.head_code])
  const headParams = getBudgetHeadParams(
    budgetHead.financial_year,
    budgetHead.head_code
  )

  return (
    <RowBudgetEntry
      title={
        <p>
          {headParams === undefined ? (
            title
          ) : (
            <Link
              to="/budgets/$year/head-{$code}"
              params={headParams}
              className={UNDERLINED_LINK_CLASS_NAME}
            >
              {title}
            </Link>
          )}
        </p>
      }
    >
      {headLabel !== null && `${headLabel}, `}
      <TextBudgetDebateLinks debates={budgetHead.debates} rowName={title} />
    </RowBudgetEntry>
  )
}

export function ListMinistryBudgetHeads({
  budgetHeads,
}: ListMinistryBudgetHeadsProps) {
  return (
    <ul className={cn(BUDGET_HEAD_LIST_CLASS_NAME, 'text-sm leading-6')}>
      {budgetHeads.map((budgetHead) => (
        <RowMinistryBudgetHead
          key={budgetHead.debates[0].report_slug}
          budgetHead={budgetHead}
        />
      ))}
    </ul>
  )
}
