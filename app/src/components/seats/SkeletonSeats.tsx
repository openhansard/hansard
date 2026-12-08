import { Skeleton } from '@/components/ui/skeleton'
import { SEAT_SQUARE_SIZE } from '@/constants/seats/constants'
import { buildChamberPlan } from '@/lib/chamberPlan'
import type { Legislature } from '@/lib/legislatureSeating'
import { cn } from '@/lib/utils'

// The Speaker and three parties, near most openings' legend
const LEGEND_LABEL_WIDTHS = ['w-16', 'w-40', 'w-28', 'w-44']

interface SkeletonSeatsProps {
  legislature: Legislature
}

export function SkeletonSeats({ legislature }: SkeletonSeatsProps) {
  const plan = buildChamberPlan({
    sittingDate: legislature.openingDate,
    squareSize: SEAT_SQUARE_SIZE,
  })
  return (
    <div className="@container min-w-0">
      <div className="bg-card border-separator rounded-lg border px-3 py-3 @lg:px-4">
        <div className="flex flex-col gap-4 @lg:flex-row @lg:items-start @lg:gap-10">
          <div className="@lg:shrink-0">
            <Skeleton style={{ width: plan.width, height: plan.height }} />
          </div>
          <div className="grid min-w-0 flex-1 gap-y-3 @lg:grid-cols-[fit-content(15rem)_minmax(0,1fr)_auto_1rem] @lg:gap-x-4 @lg:gap-y-2">
            {LEGEND_LABEL_WIDTHS.map((labelWidth, rowIndex) => (
              <div
                key={rowIndex}
                className="grid items-start text-sm leading-5 @max-lg:grid-cols-[minmax(0,1fr)_auto_1rem] @max-lg:gap-x-3 @max-lg:gap-y-1.5 @lg:col-span-full @lg:grid-cols-subgrid"
              >
                <Skeleton
                  className={cn(
                    'col-start-1 row-start-1 my-0.5 h-4',
                    labelWidth
                  )}
                />
                <Skeleton className="col-start-2 row-start-1 my-0.5 h-4 w-6 @lg:col-start-3" />
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
