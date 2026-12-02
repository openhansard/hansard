import { NoticeError } from '@/components/layout/NoticeError'
import {
  NOTICE_ERROR_MINISTRIES_DESCRIPTION,
  NOTICE_ERROR_MINISTRIES_TITLE,
} from '@/constants/ministries/constants'

interface NoticeErrorMinistriesProps {
  onRetry: () => void
  isRetrying: boolean
}

export function NoticeErrorMinistries({
  onRetry,
  isRetrying,
}: NoticeErrorMinistriesProps) {
  return (
    <NoticeError
      title={NOTICE_ERROR_MINISTRIES_TITLE}
      description={NOTICE_ERROR_MINISTRIES_DESCRIPTION}
      onRetry={onRetry}
      isRetrying={isRetrying}
    />
  )
}
