import type { BudgetSupplyBillData } from '@/api/budgets/getBudget'
import { ListBudgetEntries } from '@/components/budgets/ListBudgetEntries'
import { RowBudgetEntry } from '@/components/budgets/RowBudgetEntry'
import { TextBudgetDebateLinks } from '@/components/budgets/TextBudgetDebateLinks'
import { BUDGET_BILL_HEADING_ID } from '@/constants/budgets/constants'
import { getBudgetBillHeading, getBudgetReadingLabels } from '@/lib/budget'

interface ListBudgetBillProps {
  readings: BudgetSupplyBillData[]
  financialYear: number
}

export function ListBudgetBill({
  readings,
  financialYear,
}: ListBudgetBillProps) {
  if (readings.length === 0) return null

  const labels = getBudgetReadingLabels(readings)
  return (
    <ListBudgetEntries
      headingId={BUDGET_BILL_HEADING_ID}
      heading={getBudgetBillHeading(financialYear)}
    >
      {readings.map((reading, index) => (
        <RowBudgetEntry
          key={reading.report_slug}
          title={<p>{labels[index]}</p>}
        >
          <TextBudgetDebateLinks
            debates={[reading]}
            rowName={
              reading.stages.length === 0
                ? reading.title
                : `${labels[index]}, ${reading.title}`
            }
          />
        </RowBudgetEntry>
      ))}
    </ListBudgetEntries>
  )
}
