import { NUMBER_LOCALE } from '@/constants/constants'

interface TextMutedCountProps {
  count: number | undefined
  isLoading?: boolean
}

// While the count loads, a bar holds its place, so the labels after it do not
// move when it lands. The bar copies the value bar in HoverCardPerson, as a
// span because the count sits inside a tab's button, where a div is invalid.
export function TextMutedCount({
  count,
  isLoading = false,
}: TextMutedCountProps) {
  if (count !== undefined) {
    return (
      <span className="text-muted-foreground tabular-nums">
        {count.toLocaleString(NUMBER_LOCALE)}
      </span>
    )
  }
  if (!isLoading) return null
  return (
    <span
      data-slot="skeleton"
      className="bg-muted inline-block h-3.5 w-6 animate-pulse rounded-md"
    />
  )
}
