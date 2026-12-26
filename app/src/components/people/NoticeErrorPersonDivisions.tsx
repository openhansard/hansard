import { NoticeError } from '@/components/layout/NoticeError'
import {
  PERSON_DIVISIONS_ERROR_DESCRIPTION,
  PERSON_DIVISIONS_ERROR_TITLE,
} from '@/constants/divisions/constants'

interface NoticeErrorPersonDivisionsProps {
  onRetry: () => void
  isRetrying: boolean
}

export function NoticeErrorPersonDivisions({
  onRetry,
  isRetrying,
}: NoticeErrorPersonDivisionsProps) {
  return (
    <NoticeError
      title={PERSON_DIVISIONS_ERROR_TITLE}
      description={PERSON_DIVISIONS_ERROR_DESCRIPTION}
      onRetry={onRetry}
      isRetrying={isRetrying}
      level="h3"
    />
  )
}
