import { Skeleton } from '@/components/ui/skeleton'

const GROUP_COUNT = 3
const ENTRY_COUNT = 9

export function SkeletonMinistries() {
  return (
    <div className="space-y-6">
      {Array.from({ length: GROUP_COUNT }, (_, groupIndex) => (
        <div key={groupIndex} className="space-y-2">
          <Skeleton className="h-6 w-24" />
          <div className="gap-x-8 sm:columns-2 lg:columns-3">
            {Array.from({ length: ENTRY_COUNT }, (_, entryIndex) => (
              <Skeleton
                key={entryIndex}
                className="mb-1 h-5 w-full max-w-xs break-inside-avoid"
              />
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}
