import { Skeleton } from '@/components/ui/skeleton'

interface SkeletonSearchResultsProps {
  rowCount: number
}

export function SkeletonSearchResults({
  rowCount,
}: SkeletonSearchResultsProps) {
  return (
    <ol aria-busy="true">
      {Array.from({ length: rowCount }, (_, index) => (
        <li
          key={index}
          className="border-separator space-y-2 border-b py-4 last:border-b-0"
        >
          <Skeleton className="h-5 w-full max-w-md" />
          <Skeleton className="h-4 w-48" />
          <Skeleton className="h-4 w-full" />
        </li>
      ))}
    </ol>
  )
}
