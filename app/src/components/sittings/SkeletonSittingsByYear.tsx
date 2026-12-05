import { Skeleton } from '@/components/ui/skeleton'

const SITTING_BLOCK_COUNT = 8

export function SkeletonSittingsByYear() {
  return (
    <div>
      <Skeleton className="mb-1 h-7 w-16 lg:h-8" />
      <ol>
        {Array.from({ length: SITTING_BLOCK_COUNT }, (_, index) => (
          <li
            key={index}
            className="border-separator border-b py-5 first:pt-3 last:border-b-0"
          >
            <Skeleton className="h-7 w-32" />
            <div className="mt-1.5 space-y-1">
              <Skeleton className="h-5 w-full" />
              <Skeleton className="h-5 w-3/4" />
              <Skeleton className="h-5 w-2/3" />
            </div>
          </li>
        ))}
      </ol>
    </div>
  )
}
