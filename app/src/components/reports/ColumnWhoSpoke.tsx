import { HeadingWhoSpoke } from '@/components/reports/HeadingWhoSpoke'
import { ListWhoSpoke } from '@/components/reports/ListWhoSpoke'
import { WHO_SPOKE_COLUMN_WIDTH_CLASS_NAME } from '@/constants/reports/constants'
import { hideWhoSpoke } from '@/lib/moveWhoSpoke'
import { cn } from '@/lib/utils'
import type { WhoSpokeEntry } from '@/lib/whoSpoke'

interface ColumnWhoSpokeProps {
  entries: WhoSpokeEntry[]
  currentOrdinal: number | null
  onPick: (entry: WhoSpokeEntry) => void
}

// The list beside the text, which stays on screen as the text scrolls
export function ColumnWhoSpoke({
  entries,
  currentOrdinal,
  onPick,
}: ColumnWhoSpokeProps) {
  return (
    <div
      className={cn(
        'absolute inset-y-0 right-0 print:hidden',
        WHO_SPOKE_COLUMN_WIDTH_CLASS_NAME
      )}
    >
      <nav
        aria-label="Who spoke"
        className="sticky top-6 flex max-h-[min(calc(100vh-3rem),100%)] flex-col"
      >
        <HeadingWhoSpoke action="hide" onAction={hideWhoSpoke} />
        <div
          data-who-spoke-list
          className="relative min-h-0 [scrollbar-width:none] overflow-y-auto"
        >
          <ListWhoSpoke
            entries={entries}
            currentOrdinal={currentOrdinal}
            onPick={onPick}
          />
        </div>
      </nav>
    </div>
  )
}
