import { Skeleton } from '@/components/ui/skeleton'

const LANE_COUNT = 3

export function SkeletonOffices() {
  return (
    <div className="max-w-[53.5rem]">
      {Array.from({ length: LANE_COUNT }, (_, index) => (
        <div
          key={index}
          className="border-separator flex items-center gap-6 border-t py-1.5"
        >
          <Skeleton className="h-4 w-1/4" />
          <Skeleton className="h-2 w-1/3" />
        </div>
      ))}
    </div>
  )
}
