import { NoticeError } from '@/components/layout/NoticeError'

interface NoticeErrorSeatsProps {
  onRetry: () => void
  isRetrying: boolean
}

export function NoticeErrorSeats({
  onRetry,
  isRetrying,
}: NoticeErrorSeatsProps) {
  return (
    <NoticeError
      title="Couldn't load this page"
      description="Try again in a moment, or return to the home page."
      onRetry={onRetry}
      isRetrying={isRetrying}
      level="h1"
    />
  )
}
