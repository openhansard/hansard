import { NoticeError } from '@/components/layout/NoticeError'
import {
  NOTICE_ERROR_BUDGET_DESCRIPTION,
  NOTICE_ERROR_BUDGET_TITLE,
} from '@/constants/budgets/constants'

interface NoticeErrorBudgetProps {
  onRetry: () => void
  isRetrying: boolean
}

export function NoticeErrorBudget({
  onRetry,
  isRetrying,
}: NoticeErrorBudgetProps) {
  return (
    <NoticeError
      title={NOTICE_ERROR_BUDGET_TITLE}
      description={NOTICE_ERROR_BUDGET_DESCRIPTION}
      onRetry={onRetry}
      isRetrying={isRetrying}
      level="h1"
    />
  )
}
