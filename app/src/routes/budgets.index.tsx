import { PageBudget } from '@/components/budgets/PageBudget'
import { createFileRoute } from '@tanstack/react-router'

export const Route = createFileRoute('/budgets/')({
  component: function PageLatestBudget() {
    return <PageBudget financialYear={undefined} />
  },
})
