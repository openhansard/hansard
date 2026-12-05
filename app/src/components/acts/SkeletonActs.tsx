import { Skeleton } from '@/components/ui/skeleton'
import { ActsIndexTab } from '@/constants/acts/enums'

const ACT_ROW_COUNT = 8

interface SkeletonActsProps {
  tab?: ActsIndexTab
}

export function SkeletonActs({ tab = ActsIndexTab.A_TO_Z }: SkeletonActsProps) {
  return (
    <div className="space-y-6">
      <div className="flex max-w-md flex-col gap-2">
        <Skeleton className="h-3.5 w-16" />
        <Skeleton className="h-9 w-full" />
      </div>
      <div className="space-y-4">
        <div className="flex gap-1 p-1">
          <div className="border border-transparent px-2 py-1">
            <Skeleton className="h-5 w-12" />
          </div>
          <div className="border border-transparent px-2 py-1">
            <Skeleton className="h-5 w-14" />
          </div>
        </div>
        <div className="space-y-2">
          <Skeleton className="h-5 w-20" />
          {tab === ActsIndexTab.BY_YEAR ? (
            <div>
              <div className="bg-muted border-separator flex h-10 items-center gap-4 border-b px-2">
                <Skeleton className="h-5 w-12" />
                <Skeleton className="h-5 w-16" />
              </div>
              {Array.from({ length: ACT_ROW_COUNT }, (_, index) => (
                <div
                  key={index}
                  className="border-separator flex h-12 gap-4 border-b px-2 py-3 last:border-b-0"
                >
                  <Skeleton className="h-5 w-12" />
                  <Skeleton className="h-5 w-full max-w-md" />
                </div>
              ))}
            </div>
          ) : (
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
          )}
        </div>
      </div>
    </div>
  )
}
