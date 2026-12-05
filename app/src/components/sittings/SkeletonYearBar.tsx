import { Skeleton } from '@/components/ui/skeleton'

const YEAR_LINK_COUNT = 6

export function SkeletonYearBar() {
  return (
    <div className="border-separator -mx-5 -mt-6 flex gap-5 overflow-hidden border-b px-5 sm:mx-0 sm:gap-6 sm:px-0 md:hidden">
      {Array.from({ length: YEAR_LINK_COUNT }, (_, index) => (
        <div key={index} className="flex h-11 items-center sm:h-10">
          <Skeleton className="h-5 w-9" />
        </div>
      ))}
    </div>
  )
}
