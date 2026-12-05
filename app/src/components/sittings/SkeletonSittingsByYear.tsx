import { Skeleton } from '@/components/ui/skeleton'

const SITTING_BLOCK_COUNT = 8

export function SkeletonSittingsByYear() {
  return (
    <div>
      <Skeleton className="mb-1 h-7 w-16 lg:h-8" />
      <Skeleton className="mb-1 h-5 w-64 max-w-full" />
      <ol>
        {Array.from({ length: SITTING_BLOCK_COUNT }, (_, index) => (
          <li
            key={index}
            className="border-separator border-b py-5 first:pt-3 last:border-b-0"
          >
            <Skeleton className="h-6 w-32" />
            <Skeleton className="mt-1.5 h-4 w-96 max-w-full" />
            <Skeleton className="mt-3.5 h-4 w-full" />
            <Skeleton className="mt-1 h-4 w-3/4" />
          </li>
        ))}
      </ol>
    </div>
  )
}
