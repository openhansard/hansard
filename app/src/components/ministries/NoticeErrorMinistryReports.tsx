import { NoticeError } from '@/components/layout/NoticeError'

interface NoticeErrorMinistryReportsProps {
  onRetry: () => void
  isRetrying: boolean
}

export function NoticeErrorMinistryReports({
  onRetry,
  isRetrying,
}: NoticeErrorMinistryReportsProps) {
  return (
    <NoticeError
      title="Couldn't load the questions"
      description="Try again in a moment."
      onRetry={onRetry}
      isRetrying={isRetrying}
      level="h3"
    />
  )
}
