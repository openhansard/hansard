import type { BudgetTotalData } from '@/api/budgets/getBudget'
import { ListBudgetEntries } from '@/components/budgets/ListBudgetEntries'
import { RowBudgetEntry } from '@/components/budgets/RowBudgetEntry'
import { HeadingSection } from '@/components/layout/HeadingSection'
import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import {
  BUDGET_HEADING_CLASS_NAME,
  BUDGET_NO_TOTALS_LINE,
  BUDGET_TOTALS_HEADING,
  BUDGET_TOTALS_HEADING_ID,
  BUDGET_YEAR_WITHOUT_TOTAL_TEXT,
} from '@/constants/budgets/constants'
import {
  getBudgetEstimatesDefinition,
  getBudgetEstimatesLabel,
} from '@/lib/budget'

interface ListBudgetTotalsProps {
  totals: BudgetTotalData[]
  financialYear: number
}

export function ListBudgetTotals({
  totals,
  financialYear,
}: ListBudgetTotalsProps) {
  if (totals.length === 0) {
    if (financialYear !== BUDGET_YEAR_WITHOUT_TOTAL_TEXT) return null
    return (
      <section aria-labelledby={BUDGET_TOTALS_HEADING_ID} className="space-y-2">
        <HeadingSection
          id={BUDGET_TOTALS_HEADING_ID}
          name={BUDGET_TOTALS_HEADING}
          headingClassName={BUDGET_HEADING_CLASS_NAME}
        />
        <p className="text-muted-foreground text-sm">{BUDGET_NO_TOTALS_LINE}</p>
      </section>
    )
  }

  return (
    <ListBudgetEntries
      headingId={BUDGET_TOTALS_HEADING_ID}
      heading={BUDGET_TOTALS_HEADING}
    >
      {totals.map((total) => {
        const label = getBudgetEstimatesLabel(total.side)
        const definition = getBudgetEstimatesDefinition(total.side)
        return (
          <RowBudgetEntry
            key={`${total.side} ${total.wording_printed}`}
            title={
              <p>
                {definition === undefined ? (
                  label
                ) : (
                  <PopoverDefinition
                    definition={definition}
                    className={DEFINED_TERM_CLASS_NAME}
                  >
                    {label}
                  </PopoverDefinition>
                )}
              </p>
            }
          >
            {total.wording_printed === null
              ? total.amount_printed
              : `${total.amount_printed} ${total.wording_printed}`}
          </RowBudgetEntry>
        )
      })}
    </ListBudgetEntries>
  )
}
