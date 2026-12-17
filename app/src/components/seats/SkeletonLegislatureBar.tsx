import { Skeleton } from '@/components/ui/skeleton'

// Copies the Sittings year bar's loading shape (SkeletonYearBar)
export function SkeletonLegislatureBar() {
  return (
    <div className="-mx-5 mb-2 border-b border-transparent px-5 py-3 sm:mx-0 sm:px-0 md:hidden">
      <Skeleton className="h-9 w-full" />
    </div>
  )
}
