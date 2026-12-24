import type {
  BudgetDebateData,
  BudgetStatementData,
  BudgetSupplyBillData,
} from '@/api/budgets/getBudget'
import { LinkBudgetReport } from '@/components/budgets/LinkBudgetReport'
import { ListBudgetEntries } from '@/components/budgets/ListBudgetEntries'
import { RowBudgetEntry } from '@/components/budgets/RowBudgetEntry'
import { TextBudgetDebateLinks } from '@/components/budgets/TextBudgetDebateLinks'
import {
  BUDGET_READING_SLOT,
  BUDGET_STATEMENT_HEADING,
  BUDGET_STATEMENT_HEADING_ID,
  BUDGET_STATEMENT_IN_BILL_LINK_TEXT,
  BUDGET_STATEMENT_IN_BILL_TEMPLATE,
} from '@/constants/budgets/constants'
import { formatSittingDate } from '@/lib/format'

interface ListBudgetStatementsProps {
  statements: BudgetStatementData[]
  statementInBill: BudgetDebateData | null
  billReadings: BudgetSupplyBillData[]
}

export function ListBudgetStatements({
  statements,
  statementInBill,
  billReadings,
}: ListBudgetStatementsProps) {
  // Before 1960 the Budget speech sits inside a reading of the Bill
  const speechReading = billReadings.find(
    (reading) => reading.report_slug === statementInBill?.report_slug
  )
  if (statements.length === 0 && !speechReading) return null

  const [beforeReading, afterReading] =
    BUDGET_STATEMENT_IN_BILL_TEMPLATE.split(BUDGET_READING_SLOT)

  return (
    <ListBudgetEntries
      headingId={BUDGET_STATEMENT_HEADING_ID}
      heading={BUDGET_STATEMENT_HEADING}
    >
      {speechReading && (
        <RowBudgetEntry
          title={
            <p>
              {beforeReading}
              <LinkBudgetReport reportSlug={speechReading.report_slug}>
                {BUDGET_STATEMENT_IN_BILL_LINK_TEXT}
              </LinkBudgetReport>
              {afterReading}
            </p>
          }
        >
          {formatSittingDate(speechReading.sitting_date)}
        </RowBudgetEntry>
      )}
      {statements.map((statement) => (
        <RowBudgetEntry
          key={statement.reports[0].report_slug}
          title={<p>{statement.title}</p>}
        >
          <TextBudgetDebateLinks
            debates={statement.reports}
            rowName={statement.title}
          />
        </RowBudgetEntry>
      ))}
    </ListBudgetEntries>
  )
}
