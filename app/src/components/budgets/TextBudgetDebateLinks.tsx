import type { BudgetDebateData } from '@/api/budgets/getBudget'
import { LinkBudgetReport } from '@/components/budgets/LinkBudgetReport'
import { getFirstDebateOfEachDate } from '@/lib/budget'
import { formatSittingDate, getNameListSeparator } from '@/lib/format'
import { Fragment } from 'react'

interface TextBudgetDebateLinksProps {
  debates: BudgetDebateData[]
  rowName: string
}

export function TextBudgetDebateLinks({
  debates,
  rowName,
}: TextBudgetDebateLinksProps) {
  // A sitting day can hold several reports of one row, and its date links the
  // first in the record's order.
  const linkedDebates = getFirstDebateOfEachDate(debates)
  return linkedDebates.map((debate, index) => (
    <Fragment key={debate.report_slug}>
      {getNameListSeparator(index, linkedDebates.length)}
      <LinkBudgetReport
        reportSlug={debate.report_slug}
        label={`${formatSittingDate(debate.sitting_date)}, ${rowName}`}
      >
        {formatSittingDate(debate.sitting_date)}
      </LinkBudgetReport>
    </Fragment>
  ))
}
