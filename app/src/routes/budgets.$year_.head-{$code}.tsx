import { NoticeNotFoundBudget } from '@/components/budgets/NoticeNotFoundBudget'
import { PageBudgetHead } from '@/components/budgets/PageBudgetHead'
import { parseBudgetHeadCode, parseBudgetYear } from '@/lib/budget'
import { createFileRoute } from '@tanstack/react-router'

export const Route = createFileRoute('/budgets/$year_/head-{$code}')({
  component: function PageBudgetHeadOfYear() {
    const { year, code } = Route.useParams()
    const financialYear = parseBudgetYear(year)
    const headCode = parseBudgetHeadCode(code)

    if (financialYear === undefined || headCode === undefined) {
      return <NoticeNotFoundBudget />
    }
    return <PageBudgetHead financialYear={financialYear} headCode={headCode} />
  },
})
