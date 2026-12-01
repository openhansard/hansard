import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'

const SKELETON_SECTIONS = [
  { headingClassName: 'w-56', rowCount: 2 },
  { headingClassName: 'w-28', rowCount: 3 },
  { headingClassName: 'w-28', rowCount: 5 },
]

export function SkeletonPersonRecord() {
  return (
    <div className="space-y-6">
      {SKELETON_SECTIONS.map((section, sectionIndex) => (
        <div key={sectionIndex} className="space-y-2">
          <Skeleton className={cn('h-7', section.headingClassName)} />
          <div>
            {Array.from({ length: section.rowCount }, (_, rowIndex) => (
              <div
                key={rowIndex}
                className="border-separator flex items-center gap-6 border-t py-1.5"
              >
                <Skeleton className="h-4 w-1/4" />
                <Skeleton className="h-2 w-1/3" />
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}
