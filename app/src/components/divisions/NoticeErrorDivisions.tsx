import { NoticeError } from '@/components/layout/NoticeError'

interface NoticeErrorDivisionsProps {
  onRetry: () => void
  isRetrying: boolean
}

export function NoticeErrorDivisions({
  onRetry,
  isRetrying,
}: NoticeErrorDivisionsProps) {
  return (
    <NoticeError
      title="Couldn't load the recorded votes"
      description="Try again in a moment."
      onRetry={onRetry}
      isRetrying={isRetrying}
    />
  )
}
