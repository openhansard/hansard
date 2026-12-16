import { Skeleton } from '@/components/ui/skeleton'

// Entry counts of the first three groups of the list on 16 Dec 2026
const GROUP_ENTRY_COUNTS = [24, 5, 20]

export function SkeletonOrganisations() {
  return (
    <div className="gap-x-8 sm:columns-2 lg:columns-3">
      {GROUP_ENTRY_COUNTS.map((entryCount, groupIndex) => (
        <div key={groupIndex} className="pb-6">
          <Skeleton className="mt-0.5 mb-1.5 h-6 w-2/3 max-w-xs" />
          {Array.from({ length: entryCount }, (_, entryIndex) => (
            <div key={entryIndex} className="break-inside-avoid">
              <Skeleton className="my-0.5 h-5 w-full max-w-xs" />
            </div>
          ))}
        </div>
      ))}
    </div>
  )
}
