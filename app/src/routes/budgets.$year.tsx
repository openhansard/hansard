import { NoticeNotFoundBudget } from '@/components/budgets/NoticeNotFoundBudget'
import { PageBudget } from '@/components/budgets/PageBudget'
import { parseBudgetYear } from '@/lib/budget'
import { createFileRoute } from '@tanstack/react-router'

export const Route = createFileRoute('/budgets/$year')({
  component: function PageBudgetOfYear() {
    const { year } = Route.useParams()
    const financialYear = parseBudgetYear(year)
    if (financialYear === undefined) return <NoticeNotFoundBudget />
    return <PageBudget financialYear={financialYear} />
  },
})
