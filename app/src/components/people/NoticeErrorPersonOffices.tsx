import { NoticeError } from '@/components/layout/NoticeError'

interface NoticeErrorPersonOfficesProps {
  onRetry: () => void
  isRetrying: boolean
}

export function NoticeErrorPersonOffices({
  onRetry,
  isRetrying,
}: NoticeErrorPersonOfficesProps) {
  return (
    <NoticeError
      title="Couldn't load the offices"
      description="Try again in a moment."
      onRetry={onRetry}
      isRetrying={isRetrying}
    />
  )
}
