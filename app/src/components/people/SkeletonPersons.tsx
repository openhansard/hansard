import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'

const FILTER_WIDTHS = ['sm:w-72', 'sm:w-80']

const LETTER_GROUP_COUNT = 2

const PERSON_ROW_COUNT = 4

export function SkeletonPersons() {
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end gap-4">
        <div className="flex w-full flex-col gap-4 md:flex-row">
          <div className="flex flex-1 flex-col gap-2">
            <div className="flex h-6 items-center">
              <Skeleton className="h-4 w-16" />
            </div>
            <Skeleton className="h-9 w-full" />
          </div>
          <div className="hidden w-full flex-col gap-2 min-[32rem]:flex md:w-56">
            <div className="flex h-6 items-center">
              <Skeleton className="h-4 w-24" />
            </div>
            <Skeleton className="h-9 w-full" />
          </div>
        </div>
        <div className="flex w-full gap-2 min-[32rem]:hidden">
          <Skeleton className="h-9 flex-1" />
          <Skeleton className="h-9 flex-1" />
        </div>
        {FILTER_WIDTHS.map((filterWidth, index) => (
          <div
            key={index}
            className={cn(
              'hidden w-full flex-col gap-2 min-[32rem]:flex',
              filterWidth
            )}
          >
            <Skeleton className="h-3.5 w-20" />
            <Skeleton className="h-9 w-full" />
          </div>
        ))}
        <Skeleton className="hidden h-9 w-28 min-[32rem]:block" />
      </div>
      <div className="space-y-2">
        <div className="space-y-8">
          {Array.from({ length: LETTER_GROUP_COUNT }, (_, groupIndex) => (
            <div key={groupIndex} className="space-y-2">
              <div className="border-separator border-b pb-1">
                <Skeleton className="h-7 w-8 lg:h-8" />
              </div>
              <ol>
                {Array.from({ length: PERSON_ROW_COUNT }, (_, index) => (
                  <li
                    key={index}
                    className="border-separator space-y-1 border-b py-2 last:border-b-0"
                  >
                    <Skeleton className="h-6 w-48" />
                    <Skeleton className="h-5 w-full max-w-md" />
                  </li>
                ))}
              </ol>
            </div>
          ))}
        </div>
        <Skeleton className="h-5 w-20" />
      </div>
    </div>
  )
}
