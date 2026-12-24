import {
  NEXT_BUDGET_LABEL,
  PREVIOUS_BUDGET_LABEL,
} from '@/constants/budgets/constants'
import { VISITED_EMPHASISED_LINK_CLASS_NAME } from '@/constants/constants'
import { formatBudgetTitle } from '@/lib/budget'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface ListBudgetNeighboursProps {
  previousFinancialYear: number | null
  nextFinancialYear: number | null
}

interface RowNeighbourProps {
  label: string
  financialYear: number
  className?: string
}

function RowNeighbour({ label, financialYear, className }: RowNeighbourProps) {
  return (
    <li className={cn('min-w-0 text-sm', className)}>
      <p className="text-muted-foreground">{label}</p>
      <Link
        to="/budgets/$year"
        params={{ year: String(financialYear) }}
        className={VISITED_EMPHASISED_LINK_CLASS_NAME}
      >
        {formatBudgetTitle(financialYear)}
      </Link>
    </li>
  )
}

export function ListBudgetNeighbours({
  previousFinancialYear,
  nextFinancialYear,
}: ListBudgetNeighboursProps) {
  return (
    <ul className="grid gap-5 sm:grid-cols-2 sm:gap-8 print:hidden">
      {previousFinancialYear !== null && (
        <RowNeighbour
          label={PREVIOUS_BUDGET_LABEL}
          financialYear={previousFinancialYear}
        />
      )}
      {nextFinancialYear !== null && (
        <RowNeighbour
          label={NEXT_BUDGET_LABEL}
          financialYear={nextFinancialYear}
          className="sm:col-start-2"
        />
      )}
    </ul>
  )
}
