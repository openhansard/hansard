import type { BudgetTotalData } from '@/api/budgets/getBudget'
import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import {
  getBudgetEstimatesDefinition,
  getBudgetEstimatesLabel,
} from '@/lib/budget'

interface TextBudgetEstimatesLabelProps {
  side: BudgetTotalData['side']
}

export function TextBudgetEstimatesLabel({
  side,
}: TextBudgetEstimatesLabelProps) {
  const label = getBudgetEstimatesLabel(side)
  const definition = getBudgetEstimatesDefinition(side)
  return definition === undefined ? (
    label
  ) : (
    <PopoverDefinition
      definition={definition}
      className={DEFINED_TERM_CLASS_NAME}
    >
      {label}
    </PopoverDefinition>
  )
}
