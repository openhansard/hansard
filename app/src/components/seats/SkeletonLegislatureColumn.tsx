import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'

// The Parliaments, then the three Legislative Assemblies, as ListLegislatureColumn groups them
const GROUP_LEGISLATURE_COUNTS = [15, 3]

// Copies the Sittings year column's loading shape (SkeletonYearColumn)
export function SkeletonLegislatureColumn() {
  return (
    <div className="sticky top-8 hidden max-h-[calc(100vh-2rem)] [scrollbar-width:none] overflow-y-auto pb-4 md:block">
      {GROUP_LEGISLATURE_COUNTS.map((legislatureCount, groupIndex) => (
        <div key={groupIndex} className="mt-3.5 first:mt-0">
          {Array.from({ length: legislatureCount }, (_, legislatureIndex) => (
            <div key={legislatureIndex} className="flex h-8 items-center">
              <Skeleton
                className={cn('h-4', groupIndex === 0 ? 'w-40' : 'w-52')}
              />
            </div>
          ))}
        </div>
      ))}
    </div>
  )
}
