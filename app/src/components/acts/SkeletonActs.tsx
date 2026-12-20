import { SkeletonInline } from '@/components/layout/SkeletonInline'
import { Skeleton } from '@/components/ui/skeleton'

const ACT_ROW_COUNT = 8

// The count line and rows. The page draws the title field itself, so it stays
// mounted while the list loads.
export function SkeletonActs() {
  return (
    <div className="space-y-2">
      <div role="status">
        <p className="text-muted-foreground text-sm">
          <SkeletonInline className="h-3.5 w-10" /> Acts
        </p>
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
