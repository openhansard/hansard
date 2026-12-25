import { useGetAllBudgets } from '@/api/budgets/getAllBudgets'
import { useGetBudget } from '@/api/budgets/useGetBudget'
import { BreadcrumbBudget } from '@/components/budgets/BreadcrumbBudget'
import { ListBudgetBill } from '@/components/budgets/ListBudgetBill'
import { ListBudgetHeads } from '@/components/budgets/ListBudgetHeads'
import { ListBudgetStatements } from '@/components/budgets/ListBudgetStatements'
import { ListBudgetTotals } from '@/components/budgets/ListBudgetTotals'
import { ListBudgetYearColumn } from '@/components/budgets/ListBudgetYearColumn'
import { NoticeErrorBudget } from '@/components/budgets/NoticeErrorBudget'
import { NoticeNotFoundBudget } from '@/components/budgets/NoticeNotFoundBudget'
import { SkeletonBudget } from '@/components/budgets/SkeletonBudget'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { PageHeader } from '@/components/layout/PageHeader'
import { SkeletonInline } from '@/components/layout/SkeletonInline'
import { TextReportProblem } from '@/components/reports/TextReportProblem'
import { FormYearBar } from '@/components/sittings/FormYearBar'
import { SkeletonYearBar } from '@/components/sittings/SkeletonYearBar'
import { SkeletonYearColumn } from '@/components/sittings/SkeletonYearColumn'
import { Skeleton } from '@/components/ui/skeleton'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import {
  formatBudgetPapers,
  formatBudgetTitle,
  getBudgetPeriodFacts,
  isBudgetNotFoundError,
} from '@/lib/budget'
import { useNavigate } from '@tanstack/react-router'

interface PageBudgetProps {
  financialYear: number | undefined
}

export function PageBudget({ financialYear }: PageBudgetProps) {
  const navigate = useNavigate()
  const budgets = useGetAllBudgets({})
  const years = budgets.data?.financial_years
  const shownYear = financialYear ?? years?.[0]
  const budget = useGetBudget(
    shownYear === undefined ? undefined : { financialYear: shownYear }
  )
  const title =
    shownYear === undefined ? undefined : formatBudgetTitle(shownYear)
  useDocumentTitle(budget.data && title)

  function retryBudget() {
    if (budgets.isLoadingError) void budgets.refetch()
    if (budget.isLoadingError) void budget.refetch()
  }

  function chooseYear(year: number) {
    void navigate({ to: '/budgets/$year', params: { year: String(year) } })
  }

  if (budget.isLoadingError && isBudgetNotFoundError(budget.error)) {
    return <NoticeNotFoundBudget />
  }
  if (budgets.isLoadingError || budget.isLoadingError) {
    return (
      <NoticeErrorBudget
        onRetry={retryBudget}
        isRetrying={budgets.isRefetching || budget.isRefetching}
      />
    )
  }

  function renderFacts() {
    if (budget.data === undefined) {
      return (
        <div className="flex flex-wrap gap-x-5 gap-y-1">
          <Skeleton className="h-5 w-72 max-w-full" />
          <Skeleton className="h-5 w-56" />
        </div>
      )
    }
    const facts = [
      ...getBudgetPeriodFacts(budget.data),
      ...formatBudgetPapers(budget.data.totals),
    ]
    if (facts.length === 0) return undefined
    return (
      <p className="text-muted-foreground flex flex-wrap gap-x-5 gap-y-1 text-sm">
        {facts.map((fact) => (
          <span key={fact}>{fact}</span>
        ))}
      </p>
    )
  }

  function renderBudget() {
    if (budget.data === undefined) {
      return <SkeletonBudget financialYear={shownYear} />
    }
    const { data } = budget
    return (
      <div className="space-y-8">
        <ListBudgetStatements
          statements={data.statements}
          statementInBill={data.statement_in_bill_reading}
          billReadings={data.supply_bill}
        />
        <ListBudgetHeads
          sections={data.head_sections}
          voteOnAccount={data.vote_on_account}
          financialYear={data.financial_year}
        />
        <ListBudgetTotals
          totals={data.totals}
          financialYear={data.financial_year}
        />
        <ListBudgetBill
          readings={data.supply_bill}
          financialYear={data.financial_year}
        />
      </div>
    )
  }

  return (
    <div className="space-y-8">
      <PageHeader
        title={title ?? <SkeletonInline className="h-8 w-44 lg:h-9" />}
        titleAction={
          shownYear !== undefined && (
            <ButtonCopyLink path={`/budgets/${shownYear}`} />
          )
        }
        hasRule="phone"
        breadcrumb={<BreadcrumbBudget name={title} />}
        belowDescription={renderFacts()}
      />
      <div className="contents print:hidden">
        {years !== undefined ? (
          <FormYearBar
            years={years}
            activeYear={shownYear}
            onChooseYear={chooseYear}
          />
        ) : (
          <SkeletonYearBar />
        )}
      </div>
      <div className="md:grid md:grid-cols-[14.5rem_minmax(0,1fr)] md:items-start md:gap-x-12 print:block">
        {years !== undefined ? (
          <ListBudgetYearColumn years={years} activeYear={shownYear} />
        ) : (
          <SkeletonYearColumn />
        )}
        {renderBudget()}
      </div>
      <div className="border-separator border-t pt-4">
        {title !== undefined && <TextReportProblem title={title} />}
      </div>
    </div>
  )
}
