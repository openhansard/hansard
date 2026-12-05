import { Skeleton } from '@/components/ui/skeleton'

export function SkeletonYearBar() {
  return (
    <div className="border-separator -mx-5 -mt-6 border-b px-5 py-1 sm:mx-0 sm:px-0 md:hidden">
      <Skeleton className="h-9 w-full" />
    </div>
  )
}
