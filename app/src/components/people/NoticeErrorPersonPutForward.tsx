import { NoticeError } from '@/components/layout/NoticeError'
import {
  PUT_FORWARD_ERROR_DESCRIPTION,
  PUT_FORWARD_ERROR_TITLE,
} from '@/constants/putForward/constants'

interface NoticeErrorPersonPutForwardProps {
  onRetry: () => void
  isRetrying: boolean
}

export function NoticeErrorPersonPutForward({
  onRetry,
  isRetrying,
}: NoticeErrorPersonPutForwardProps) {
  return (
    <NoticeError
      title={PUT_FORWARD_ERROR_TITLE}
      description={PUT_FORWARD_ERROR_DESCRIPTION}
      onRetry={onRetry}
      isRetrying={isRetrying}
      level="h3"
    />
  )
}
