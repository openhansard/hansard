import { Skeleton } from '@/components/ui/skeleton'
import { PAGE_TITLE_CLASS_NAME } from '@/constants/constants'
import { cn } from '@/lib/utils'
import type { ReactNode } from 'react'

const PHONE_ONLY_CLASS_NAME = 'min-[32rem]:hidden'

interface SkeletonPageHeaderProps {
  title?: ReactNode
  description?: ReactNode
  descriptionLineCount: number
  phoneDescriptionLineCount?: number
  descriptionClassName?: string
  breadcrumb?: ReactNode
  belowDescription?: ReactNode
}

export function SkeletonPageHeader({
  title,
  description,
  descriptionLineCount,
  phoneDescriptionLineCount = descriptionLineCount,
  descriptionClassName = 'max-w-prose',
  breadcrumb,
  belowDescription,
}: SkeletonPageHeaderProps) {
  return (
    <div className="border-separator space-y-4 border-b pb-6">
      <div className="print:hidden">
        {breadcrumb ?? <Skeleton className="h-5 w-48 max-sm:h-8 max-sm:w-20" />}
      </div>
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="flex min-w-0 flex-1 flex-col gap-2">
          {title === undefined ? (
            <Skeleton className="h-8 w-full max-w-md lg:h-9" />
          ) : (
            <h1 className={PAGE_TITLE_CLASS_NAME}>{title}</h1>
          )}
          {description !== undefined && (
            <div className="text-muted-foreground max-w-prose text-base">
              {description}
            </div>
          )}
          {description === undefined && phoneDescriptionLineCount > 0 && (
            <div className={descriptionClassName}>
              {Array.from({ length: phoneDescriptionLineCount }, (_, index) => (
                <Skeleton
                  key={index}
                  className={cn(
                    'my-0.5 h-5 w-full',
                    phoneDescriptionLineCount > 1 &&
                      index === phoneDescriptionLineCount - 1 &&
                      'w-2/3',
                    index >= descriptionLineCount && PHONE_ONLY_CLASS_NAME
                  )}
                />
              ))}
            </div>
          )}
          {belowDescription}
        </div>
      </div>
    </div>
  )
}
