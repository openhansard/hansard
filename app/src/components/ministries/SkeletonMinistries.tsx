import { Skeleton } from '@/components/ui/skeleton'

const GROUP_COUNT = 3
const ENTRY_COUNT = 9
const NOTE_COUNT = 3

export function SkeletonMinistries() {
  return (
    <div className="space-y-6">
      {Array.from({ length: GROUP_COUNT }, (_, groupIndex) => (
        <div key={groupIndex} className="space-y-2">
          <Skeleton className="h-7 w-24" />
          <div className="gap-x-8 sm:columns-2 lg:columns-3">
            {Array.from({ length: ENTRY_COUNT }, (_, entryIndex) => (
              <div key={entryIndex} className="break-inside-avoid pb-2">
                <Skeleton className="h-6 w-full max-w-xs" />
                <Skeleton className="h-4 w-2/3 max-w-xs" />
              </div>
            ))}
          </div>
        </div>
      ))}
      <div className="border-separator border-t pt-3">
        <Skeleton className="h-5 w-56" />
      </div>
      <div className="space-y-4">
        <div className="border-separator border-b pb-1">
          <Skeleton className="h-7 w-24" />
        </div>
        <div className="max-w-prose space-y-3 pl-5">
          {Array.from({ length: NOTE_COUNT }, (_, noteIndex) => (
            <Skeleton key={noteIndex} className="h-5 w-full" />
          ))}
        </div>
      </div>
    </div>
  )
}
