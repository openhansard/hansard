import { Skeleton } from '@/components/ui/skeleton'
import type { ReactNode } from 'react'

interface SkeletonPageHeaderProps {
  descriptionLineCount: number
  belowDescription?: ReactNode
}

export function SkeletonPageHeader({
  descriptionLineCount,
  belowDescription,
}: SkeletonPageHeaderProps) {
  return (
    <div className="border-separator space-y-4 border-b pb-6">
      <div className="print:hidden">
        <Skeleton className="h-5 w-48 max-sm:h-8 max-sm:w-20" />
      </div>
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="flex min-w-0 flex-1 flex-col gap-2">
          <Skeleton className="h-8 w-full max-w-md lg:h-9" />
          {descriptionLineCount > 0 && (
            <div className="max-w-prose">
              {Array.from({ length: descriptionLineCount }, (_, index) => (
                <Skeleton key={index} className="h-6 w-full" />
              ))}
            </div>
          )}
          {belowDescription}
        </div>
      </div>
    </div>
  )
}
