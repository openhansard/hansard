import { NoticeError } from '@/components/layout/NoticeError'
import type { ErrorComponentProps } from '@tanstack/react-router'
import { useRouter } from '@tanstack/react-router'
import { useState } from 'react'

export function NoticeErrorPage({ reset }: ErrorComponentProps) {
  const router = useRouter()
  const [isRetrying, setIsRetrying] = useState<boolean>(false)

  function retry() {
    setIsRetrying(true)
    reset()
    void router.invalidate().finally(function stopRetrying() {
      setIsRetrying(false)
    })
  }

  return (
    <NoticeError
      title="Couldn't load this page"
      description="Try again in a moment, or return to the home page."
      onRetry={retry}
      isRetrying={isRetrying}
      level="h1"
    />
  )
}
