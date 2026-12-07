import { cn } from '@/lib/utils'

interface SkeletonInlineProps {
  className?: string
}

// A bar that sits inside a line of words, where a name, number or date from
// the data will land. It is a span so it can sit inside a heading, a
// paragraph or a link, and it copies the value bar in TextMutedCount.
export function SkeletonInline({ className }: SkeletonInlineProps) {
  return (
    <span
      data-slot="skeleton"
      className={cn(
        'bg-muted inline-block animate-pulse rounded-md align-middle',
        className
      )}
    />
  )
}
