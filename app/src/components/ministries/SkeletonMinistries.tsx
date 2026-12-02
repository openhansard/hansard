import { Skeleton } from '@/components/ui/skeleton'

const GROUP_COUNT = 3
const ENTRY_COUNT = 6

export function SkeletonMinistries() {
  return (
    <div className="space-y-8">
      {Array.from({ length: GROUP_COUNT }, (_, groupIndex) => (
        <div key={groupIndex} className="space-y-2">
          <Skeleton className="h-6 w-40" />
          <ul className="gap-x-8 sm:columns-2 lg:columns-3">
            {Array.from({ length: ENTRY_COUNT }, (_, entryIndex) => (
              <li key={entryIndex} className="space-y-1 pb-3">
                <Skeleton className="h-5 w-48 max-w-full" />
                <Skeleton className="h-4 w-32 max-w-full" />
              </li>
            ))}
          </ul>
        </div>
      ))}
    </div>
  )
}
