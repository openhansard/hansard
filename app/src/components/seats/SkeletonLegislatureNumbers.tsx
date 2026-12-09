import { Skeleton } from '@/components/ui/skeleton'
import { LEGISLATIVE_ASSEMBLY_LABEL } from '@/constants/constants'
import { PARLIAMENT_RUN_LABEL } from '@/constants/seats/constants'
import { cn } from '@/lib/utils'

// The three Legislative Assemblies, then the Parliaments, as ListLegislatureNumbers runs them
const SKELETON_RUNS = [
  {
    label: LEGISLATIVE_ASSEMBLY_LABEL,
    count: 3,
    runClassName: 'shrink-0',
    itemClassName: 'w-12',
    barClassName: 'w-8',
  },
  {
    label: PARLIAMENT_RUN_LABEL,
    count: 15,
    runClassName: 'min-w-0 flex-1',
    itemClassName: 'min-w-0 flex-1',
    barClassName: 'w-4',
  },
]

// Copies ListLegislatureNumbers: its run labels as words and a bar for each number
export function SkeletonLegislatureNumbers() {
  return (
    <div className="hidden items-end gap-x-6 md:flex">
      {SKELETON_RUNS.map((run) => (
        <div key={run.label} className={run.runClassName}>
          <div className="text-muted-foreground border-separator border-b text-center text-[13px] leading-5">
            {run.label}
          </div>
          <div className="mt-0.5 flex">
            {Array.from({ length: run.count }, (_, index) => (
              <div
                key={index}
                className={cn(
                  'flex h-8 items-center justify-center',
                  run.itemClassName
                )}
              >
                <Skeleton className={cn('h-4', run.barClassName)} />
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}
