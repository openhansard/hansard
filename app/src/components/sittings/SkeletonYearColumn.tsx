import { Skeleton } from '@/components/ui/skeleton'

const DECADE_YEAR_COUNTS = [7, 10, 10, 10, 10, 10, 10, 5]

export function SkeletonYearColumn() {
  return (
    <div className="sticky top-8 hidden max-h-[calc(100vh-2rem)] [scrollbar-width:none] overflow-y-auto pb-4 md:block">
      {DECADE_YEAR_COUNTS.map((yearCount, decadeIndex) => (
        <div
          key={decadeIndex}
          className="mt-3.5 grid grid-cols-5 gap-x-3 first:mt-0"
        >
          {Array.from({ length: yearCount }, (_, yearIndex) => (
            <Skeleton key={yearIndex} className="h-8" />
          ))}
        </div>
      ))}
    </div>
  )
}
