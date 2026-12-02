import { NoticeError } from '@/components/layout/NoticeError'
import {
  NOTICE_ERROR_MINISTRY_DESCRIPTION,
  NOTICE_ERROR_MINISTRY_TITLE,
} from '@/constants/ministries/constants'

interface NoticeErrorMinistryProps {
  onRetry: () => void
  isRetrying: boolean
}

export function NoticeErrorMinistry({
  onRetry,
  isRetrying,
}: NoticeErrorMinistryProps) {
  return (
    <NoticeError
      title={NOTICE_ERROR_MINISTRY_TITLE}
      description={NOTICE_ERROR_MINISTRY_DESCRIPTION}
      onRetry={onRetry}
      isRetrying={isRetrying}
      level="h1"
    />
  )
}
