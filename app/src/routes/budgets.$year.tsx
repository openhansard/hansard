import { useGetBudget } from '@/api/budgets/useGetBudget'
import { BreadcrumbBudget } from '@/components/budgets/BreadcrumbBudget'
import { ListBudgetBill } from '@/components/budgets/ListBudgetBill'
import { ListBudgetHeads } from '@/components/budgets/ListBudgetHeads'
import { ListBudgetNeighbours } from '@/components/budgets/ListBudgetNeighbours'
import { ListBudgetStatements } from '@/components/budgets/ListBudgetStatements'
import { ListBudgetTotals } from '@/components/budgets/ListBudgetTotals'
import { NoticeErrorBudget } from '@/components/budgets/NoticeErrorBudget'
import { NoticeNotFoundBudget } from '@/components/budgets/NoticeNotFoundBudget'
import { SkeletonBudget } from '@/components/budgets/SkeletonBudget'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { PageHeader } from '@/components/layout/PageHeader'
import { TextReportProblem } from '@/components/reports/TextReportProblem'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import {
  formatBudgetPapers,
  formatBudgetTitle,
  getBudgetPeriodFacts,
  isBudgetNotFoundError,
  parseBudgetYear,
} from '@/lib/budget'
import { createFileRoute } from '@tanstack/react-router'

export const Route = createFileRoute('/budgets/$year')({
  component: function PageBudget() {
    const { year } = Route.useParams()
    const financialYear = parseBudgetYear(year)
    const budget = useGetBudget(
      financialYear === undefined ? undefined : { financialYear }
    )
    const title = formatBudgetTitle(year)
    useDocumentTitle(budget.data && title)

    function retryBudget() {
      void budget.refetch()
    }

    if (
      financialYear === undefined ||
      (budget.isLoadingError && isBudgetNotFoundError(budget.error))
    ) {
      return <NoticeNotFoundBudget />
    }
    if (budget.isLoading) return <SkeletonBudget year={year} />
    if (budget.isLoadingError || !budget.data) {
      return (
        <NoticeErrorBudget
          onRetry={retryBudget}
          isRetrying={budget.isRefetching}
        />
      )
    }

    const { data } = budget
    const facts = [
      ...getBudgetPeriodFacts(data),
      ...formatBudgetPapers(data.totals),
    ]

    return (
      <div className="space-y-8">
        <PageHeader
          title={title}
          titleAction={<ButtonCopyLink path={`/budgets/${year}`} />}
          breadcrumb={<BreadcrumbBudget name={title} />}
          belowDescription={
            facts.length > 0 && (
              <p className="text-muted-foreground flex flex-wrap gap-x-5 gap-y-1 text-sm">
                {facts.map((fact) => (
                  <span key={fact}>{fact}</span>
                ))}
              </p>
            )
          }
        />
        <ListBudgetStatements
          statements={data.statements}
          statementInBill={data.statement_in_bill_reading}
          billReadings={data.supply_bill}
        />
        <ListBudgetHeads
          sections={data.head_sections}
          voteOnAccount={data.vote_on_account}
        />
        <ListBudgetTotals
          totals={data.totals}
          financialYear={data.financial_year}
        />
        <ListBudgetBill
          readings={data.supply_bill}
          financialYear={data.financial_year}
        />
        <ListBudgetNeighbours
          previousFinancialYear={data.previous_financial_year}
          nextFinancialYear={data.next_financial_year}
        />
        <div className="border-separator border-t pt-4">
          <TextReportProblem title={title} />
        </div>
      </div>
    )
  },
})
