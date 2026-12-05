import { Skeleton } from '@/components/ui/skeleton'

export function SkeletonSittingSource() {
  return (
    <div className="border-separator space-y-1 border-t pt-4">
      <Skeleton className="h-5 w-48" />
      <Skeleton className="h-5 w-64 print:hidden" />
    </div>
  )
}
