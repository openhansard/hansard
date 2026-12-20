import { Skeleton } from '@/components/ui/skeleton'

const ACT_ROW_COUNT = 8

// The status region the count lands in, and the rows of one tab. The page draws
// the title field and the tabs itself, so they stay mounted while the list
// loads.
export function SkeletonActs() {
  return (
    <div className="space-y-2">
      <div role="status">
        <p className="sr-only">Acts</p>
      </div>
      <ol>
        {Array.from({ length: ACT_ROW_COUNT }, (_, index) => (
          <li
            key={index}
            className="border-separator border-b py-2 last:border-b-0"
          >
            <Skeleton className="h-6 w-full max-w-md" />
          </li>
        ))}
      </ol>
    </div>
  )
}
