import type { MinistryBudgetHeadData } from '@/api/offices/getMinistry'
import { LinkBudgetReport } from '@/components/budgets/LinkBudgetReport'
import { RowBudgetEntry } from '@/components/budgets/RowBudgetEntry'
import { TextBudgetDebateLinks } from '@/components/budgets/TextBudgetDebateLinks'
import {
  BUDGET_DEVELOPMENT_ESTIMATES_LABEL,
  BUDGET_HEAD_LIST_CLASS_NAME,
} from '@/constants/budgets/constants'
import { formatBudgetHeads, formatBudgetTitle } from '@/lib/budget'
import {
  formatMinistryBudgetYearTitle,
  getMinistryBudgetYears,
  isBudgetYearWithNamedHeads,
  isDevelopmentHead,
  type MinistryBudgetYear,
} from '@/lib/ministryBudget'
import { cn } from '@/lib/utils'

interface ListMinistryBudgetHeadsProps {
  budgetHeads: MinistryBudgetHeadData[]
}

function RowMinistryBudgetHead({
  budgetHead,
}: {
  budgetHead: MinistryBudgetHeadData
}) {
  const title = formatBudgetTitle(budgetHead.financial_year)

  return (
    <RowBudgetEntry
      title={
        <p>
          <LinkBudgetReport reportSlug={budgetHead.debates[0].report_slug}>
            {title}
          </LinkBudgetReport>
        </p>
      }
    >
      <TextBudgetDebateLinks debates={budgetHead.debates} rowName={title} />
    </RowBudgetEntry>
  )
}

function RowNamedBudgetHead({
  budgetHead,
}: {
  budgetHead: MinistryBudgetHeadData
}) {
  const title = formatBudgetTitle(budgetHead.financial_year)
  const headLabel =
    budgetHead.head_code === null
      ? null
      : formatBudgetHeads([budgetHead.head_code])
  const headName = budgetHead.body_printed ?? headLabel
  const rowName = [headName, headLabel, title].filter(Boolean).join(', ')

  return (
    <li className="pl-3 -indent-3">
      <LinkBudgetReport
        reportSlug={budgetHead.debates[0].report_slug}
        label={rowName}
      >
        {headName}
      </LinkBudgetReport>
      {', '}
      <TextBudgetDebateLinks debates={budgetHead.debates} rowName={rowName} />
    </li>
  )
}

function RowMinistryBudgetYear({
  budgetYear,
}: {
  budgetYear: MinistryBudgetYear
}) {
  const developmentHeads = budgetYear.budgetHeads.filter(isDevelopmentHead)
  const otherHeads = budgetYear.budgetHeads.filter(
    (budgetHead) => !isDevelopmentHead(budgetHead)
  )

  return (
    <RowBudgetEntry title={<p>{formatMinistryBudgetYearTitle(budgetYear)}</p>}>
      <ul className="space-y-0.5">
        {otherHeads.map((budgetHead) => (
          <RowNamedBudgetHead
            key={budgetHead.debates[0].report_slug}
            budgetHead={budgetHead}
          />
        ))}
      </ul>
      {developmentHeads.length > 0 && (
        <>
          <p className="text-foreground pt-1">
            {BUDGET_DEVELOPMENT_ESTIMATES_LABEL}
          </p>
          <ul className="space-y-0.5">
            {developmentHeads.map((budgetHead) => (
              <RowNamedBudgetHead
                key={budgetHead.debates[0].report_slug}
                budgetHead={budgetHead}
              />
            ))}
          </ul>
        </>
      )}
    </RowBudgetEntry>
  )
}

export function ListMinistryBudgetHeads({
  budgetHeads,
}: ListMinistryBudgetHeadsProps) {
  return (
    <ul className={cn(BUDGET_HEAD_LIST_CLASS_NAME, 'text-sm leading-6')}>
      {getMinistryBudgetYears(budgetHeads).map((budgetYear) =>
        isBudgetYearWithNamedHeads(budgetYear) ? (
          <RowMinistryBudgetYear
            key={budgetYear.financialYear}
            budgetYear={budgetYear}
          />
        ) : (
          <RowMinistryBudgetHead
            key={budgetYear.financialYear}
            budgetHead={budgetYear.budgetHeads[0]}
          />
        )
      )}
    </ul>
  )
}
