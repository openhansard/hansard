import { NoticeError } from '@/components/layout/NoticeError'
import { AnalyticsEvent } from '@/constants/analytics/enums'
import {
  SEARCH_RATE_LIMITED_DESCRIPTION,
  SEARCH_RATE_LIMITED_TITLE,
} from '@/constants/search/constants'
import { countEvent } from '@/lib/analytics'
import { useEffect } from 'react'

interface NoticeErrorSearchRateLimitedProps {
  onRetry: () => void
  isRetrying: boolean
}

export function NoticeErrorSearchRateLimited({
  onRetry,
  isRetrying,
}: NoticeErrorSearchRateLimitedProps) {
  useEffect(function countSearchRateLimited() {
    countEvent(AnalyticsEvent.SEARCH_RATE_LIMITED)
  }, [])
  return (
    <NoticeError
      title={SEARCH_RATE_LIMITED_TITLE}
      description={SEARCH_RATE_LIMITED_DESCRIPTION}
      onRetry={onRetry}
      isRetrying={isRetrying}
      level="h3"
    />
  )
}
