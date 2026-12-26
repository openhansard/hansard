import { Skeleton } from '@/components/ui/skeleton'

const ROW_COUNT = 8

export function SkeletonDivisions() {
  return (
    <div className="space-y-6">
      <Skeleton className="h-5 w-36" />
      <div className="space-y-2">
        <Skeleton className="h-7 w-32" />
        <ol className="pt-8">
          {Array.from({ length: ROW_COUNT }, (_, index) => (
            <li
              key={index}
              className="border-separator flex items-start gap-3 border-b py-2 last:border-b-0"
            >
              <Skeleton className="hidden h-5 w-32 shrink-0 md:block" />
              <div className="min-w-0 flex-1 space-y-1">
                <Skeleton className="h-5 w-full max-w-md" />
                <Skeleton className="h-5 w-28 md:hidden" />
                <Skeleton className="h-5 w-32 md:hidden" />
              </div>
              <Skeleton className="hidden h-5 w-40 shrink-0 md:block" />
              <Skeleton className="h-5 w-32 shrink-0" />
            </li>
          ))}
        </ol>
      </div>
    </div>
  )
}
