import { HeadingNotice } from '@/components/layout/HeadingNotice'
import { Button } from '@/components/ui/button'
import { Spinner } from '@/components/ui/spinner'
import { Link } from '@tanstack/react-router'
import { ChevronLeft, RotateCw, TriangleAlert } from 'lucide-react'

interface NoticeErrorProps {
  title: string
  description: string
  onRetry: () => void
  isRetrying: boolean
  level?: 'h1' | 'h2' | 'h3'
}

export function NoticeError({
  title,
  description,
  onRetry,
  isRetrying,
  level,
}: NoticeErrorProps) {
  return (
    <div
      role="alert"
      className="flex w-full flex-col items-center justify-center gap-12 py-24"
    >
      <div className="flex flex-col items-center justify-center gap-3 text-center">
        <TriangleAlert
          size={40}
          aria-hidden="true"
          className="text-destructive"
        />
        <HeadingNotice title={title} level={level} />
        <p className="text-muted-foreground max-w-100 text-sm">{description}</p>
      </div>
      <div className="flex flex-row flex-wrap items-center justify-center gap-4">
        <Button variant="outline" asChild>
          <Link to="/">
            <ChevronLeft />
            Back to home
          </Link>
        </Button>
        <Button variant="default" disabled={isRetrying} onClick={onRetry}>
          {isRetrying ? (
            <>
              <Spinner />
              Retrying…
            </>
          ) : (
            <>
              <RotateCw />
              Try again
            </>
          )}
        </Button>
      </div>
    </div>
  )
}
