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
      title="Couldn't load the seats"
      description="Try again in a moment."
      onRetry={onRetry}
      isRetrying={isRetrying}
      level="h1"
    />
  )
}
