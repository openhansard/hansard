import { Skeleton } from '@/components/ui/skeleton'

// Entry counts of the first three groups of the list on 16 Dec 2026
const GROUP_ENTRY_COUNTS = [24, 5, 20]

export function SkeletonOrganisations() {
  return (
    <div>
      {GROUP_ENTRY_COUNTS.map((entryCount, groupIndex) => (
        <div
          key={groupIndex}
          className="border-separator border-t py-5 first:border-t-0 first:pt-0"
        >
          <Skeleton className="mt-0.5 mb-2.5 h-6 w-2/3 max-w-xs" />
          <div className="gap-x-8 sm:columns-2 lg:columns-3">
            {Array.from({ length: entryCount }, (_, entryIndex) => (
              <div key={entryIndex} className="break-inside-avoid">
                <Skeleton className="my-0.5 h-5 w-full max-w-xs" />
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}
