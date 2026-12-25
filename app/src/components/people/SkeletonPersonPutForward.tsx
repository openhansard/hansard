import { TextPutForwardScopeNote } from '@/components/people/TextPutForwardScopeNote'
import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'

const PARLIAMENT_LINE_WIDTHS = [
  ['w-4/5', 'w-2/3', 'w-3/4'],
  ['w-2/3', 'w-1/2'],
]

export function SkeletonPersonPutForward() {
  return (
    <div className="space-y-4">
      <TextPutForwardScopeNote />
      <div className="space-y-8">
        {PARLIAMENT_LINE_WIDTHS.map((lineWidths, parliamentIndex) => (
          <div key={parliamentIndex} className="space-y-2">
            <Skeleton className="h-7 w-40" />
            <div className="space-y-2">
              <Skeleton className="h-5 w-24" />
              <div className="space-y-2 pl-5">
                {lineWidths.map((lineWidth, lineIndex) => (
                  <Skeleton key={lineIndex} className={cn('h-5', lineWidth)} />
                ))}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
