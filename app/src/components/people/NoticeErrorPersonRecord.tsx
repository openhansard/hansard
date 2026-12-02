import { NoticeError } from '@/components/layout/NoticeError'

interface NoticeErrorPersonRecordProps {
  onRetry: () => void
  isRetrying: boolean
}

export function NoticeErrorPersonRecord({
  onRetry,
  isRetrying,
}: NoticeErrorPersonRecordProps) {
  return (
    <NoticeError
      title="Couldn't load the memberships, offices, and activity"
      description="Try again in a moment."
      onRetry={onRetry}
      isRetrying={isRetrying}
    />
  )
}
